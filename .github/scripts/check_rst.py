"""Check the collection documentation and optionally update selected module pages."""

import argparse
import re
import subprocess
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

from docutils import nodes
from docutils.core import publish_doctree
from docutils.utils import SystemMessage

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs"


def update(module, directory):
    if (
        not re.fullmatch(r"splunk_\w+", module)
        or not (ROOT / "plugins/modules" / f"{module}.py").is_file()
    ):
        raise ValueError(f"Unknown module {module}")
    name = f"splunk.es.{module}_module.rst"
    source = (directory / name).read_text(encoding="utf-8")
    if not source.startswith(".. Created with antsibull-docs") or "New in splunk.es" not in source:
        raise ValueError(f"Expected simplified RST for {module}")

    # Correct the Choices tag and the link paths from antsibull-docs 2.23.0.
    source = source.replace('<b">Choices:</b>', "<b>Choices:</b>")
    source = re.sub(r"<(splunk_\w+_module\.rst)>", r"<splunk.es.\1>", source)
    source = re.sub(r"href='\.\./\.\./splunk/es/(\w+)\.html'", r"href='splunk.es.\1.rst'", source)
    source = source.replace(
        "href='../../ansible/builtin/",
        "href='https://docs.ansible.com/projects/ansible/latest/collections/ansible/builtin/",
    )
    (DOCS / name).write_text(source.rstrip() + "\n", encoding="utf-8")


class TableParser(HTMLParser):
    """Check the tags and collect link targets in raw HTML tables."""

    def __init__(self):
        super().__init__()
        self.stack = []
        self.ids = []
        self.links = []

    def handle_starttag(self, tag, attrs):
        if not re.fullmatch("[a-z][a-z0-9-]*", tag):
            raise ValueError(f"Invalid HTML tag <{tag}>")
        if self.stack and self.stack[-1] == "ul" and tag != "li":
            raise ValueError(f"Unexpected <{tag}> in a list")
        if tag not in {"br", "hr", "img", "wbr", "col"}:
            self.stack.append(tag)
        for key, value in attrs:
            if key == "id":
                self.ids.append(value)
            elif key == "href":
                if not value:
                    raise ValueError("Empty HTML link")
                self.links.append(value)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)

    def handle_endtag(self, tag):
        if not self.stack or self.stack.pop() != tag:
            raise ValueError(f"Unexpected closing tag </{tag}>")

    def close(self):
        super().close()
        if self.stack:
            raise ValueError(f"Unclosed HTML tags {self.stack}")


def inspect_page(path):
    source = path.read_text(encoding="utf-8")
    if re.search(r"^\s*\.\.\s*rst-class::", source, re.M):
        raise ValueError("Remove the rst-class directive")
    tree = publish_doctree(
        source,
        source_path=str(path),
        settings_overrides={
            "file_insertion_enabled": False,
            "halt_level": 2,
            "report_level": 2,
        },
    )
    ids = set(tree.ids)
    links = [node["refuri"] for node in tree.findall(nodes.reference) if "refuri" in node]
    for node in tree.findall(nodes.raw):
        if "html" not in node["format"].split():
            continue
        parser = TableParser()
        parser.feed(node.astext())
        parser.close()
        for target in parser.ids:
            if not target or target in {"parameter-", "return-"} or target in ids:
                raise ValueError(f"Invalid or duplicate HTML ID {target!r}")
            ids.add(target)
        links.extend(parser.links)
    return ids, links


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--update-from", type=Path, help="Directory with generated simplified RST")
    cli.add_argument("modules", nargs="*", help="Short module names to update")
    args = cli.parse_args()
    if bool(args.modules) != bool(args.update_from):
        cli.error("Specify both --update-from and module names")
    for module in args.modules:
        update(module, args.update_from)

    tracked = subprocess.check_output(["git", "ls-files", "-z", "*.rst"], cwd=ROOT, text=True)
    paths = {ROOT / name for name in tracked.split("\0") if name}
    paths.update(DOCS.glob("splunk.es.*.rst"))
    errors = []
    pages = {}
    for path in sorted(paths):
        try:
            pages[path] = inspect_page(path)
        except (ValueError, OSError, SystemMessage) as exc:
            errors.append(f"{path.relative_to(ROOT)} - {exc}")

    for path, (_ids, links) in pages.items():
        for link in links:
            url = urlsplit(link)
            if url.scheme or url.netloc:
                continue
            target = (path.parent / unquote(url.path)).resolve() if url.path else path
            if not target.exists() or (
                url.fragment and target in pages and unquote(url.fragment) not in pages[target][0]
            ):
                errors.append(f"{path.relative_to(ROOT)} - broken link {link}")

    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    linked = set(re.findall(r"/blob/main/docs/([^)]+\.rst)\)", readme))
    for module in (ROOT / "plugins/modules").glob("splunk_*.py"):
        name = f"splunk.es.{module.stem}_module.rst"
        if name not in linked:
            errors.append(f"README.md - missing link to {name}")
    for name in sorted(linked):
        if DOCS / name not in paths:
            errors.append(f"README.md - missing page {name}")
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"Checked {len(pages)} RST files.")


if __name__ == "__main__":
    main()
