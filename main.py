from argparse import ArgumentParser
from gettext import translation
from os import scandir
from pathlib import Path

_ = translation("main", localedir="i18n", languages=["zh_CN"], fallback=True).gettext


def parse_args():
    parser = ArgumentParser()
    parser.add_argument("-v", "--verbose", action="store_true", help="verbose output")
    parser.add_argument("--prefix", type=str, help=_("prefix for the output file"))
    parser.add_argument(
        "--filter",
        type=str,
        default=["mp4", "mkv"],
        help=_("file extensions to filter"),
        action="append",
    )
    parser.add_argument(
        "source", type=str, default=".", nargs="?", help=_("Source directory")
    )
    parser.add_argument("output", type=str, help=_("Output directory"))
    return parser.parse_args()


argv = parse_args()


def scan_dir(dir_path: str | Path) -> list[Path]:
    item: list[Path] = []
    for entry in scandir(dir_path):
        if entry.is_dir():
            item.extend(scan_dir(entry.path))
        elif entry.is_file() and entry.name.split(".")[-1] in argv.filter:
            item.append(Path(entry.path))
    return item


def write_file(file_path: Path):
    file_relative = file_path.relative_to(argv.source)
    output_file: Path = argv.output / file_relative.with_suffix(".strm")
    if not output_file.parent.exists():
        # create the parent directory if it doesn't exist
        output_file.parent.mkdir(parents=True, exist_ok=True)

    content = str(argv.prefix / file_relative)
    output_file.write_text(content, encoding="utf-8")


def main():
    if argv.prefix is None:
        argv.prefix = Path(argv.source).absolute()
    else:
        argv.prefix = Path(argv.prefix)
    result = scan_dir(argv.source)
    output = argv.output = Path(argv.output)
    if not output.exists():
        output.mkdir(parents=True)
    for file_path in result:
        write_file(file_path)


if __name__ == "__main__":
    main()
