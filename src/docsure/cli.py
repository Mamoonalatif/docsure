import argparse
import json
from pathlib import Path


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="docsure", description="Receipt reader that knows when it is unsure"
    )
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("download", help="fetch CORD v2 (2.3 GB)")
    p = sub.add_parser("unpack", help="turn the parquet files into images and labels (needs pyarrow)")
    p.add_argument("--delete-raw", action="store_true", help="delete each parquet file once unpacked")
    p = sub.add_parser("ocr", help="OCR the unpacked receipts and cache the readings")
    p.add_argument("--delete-images", action="store_true", help="delete each image once read")
    p = sub.add_parser("eval", help="run the experiments")
    p.add_argument("--seeds", type=int, default=20)
    p.add_argument("--ranker-size", type=int, default=500)
    p.add_argument("--save-model", action="store_true")
    p = sub.add_parser("extract", help="read one receipt image")
    p.add_argument("image", type=Path)
    p = sub.add_parser("serve", help="web upload and review queue on 127.0.0.1")
    p.add_argument("--port", type=int, default=8000)
    for command in sub.choices.values():
        command.add_argument("--data", type=Path, default=Path("data"))
    args = parser.parse_args(argv)

    if args.command in ("download", "unpack", "ocr", "eval"):
        from . import data

        if args.command == "download":
            data.download(args.data / "raw")
        elif args.command == "unpack":
            data.unpack(args.data / "raw", args.data / "images", args.delete_raw)
        elif args.command == "ocr":
            data.cache_ocr(args.data / "images", args.data / "ocr", args.delete_images)
        else:
            from . import evaluate
            from .predict import MODEL_PATH

            result = evaluate.run(
                data.load_records(args.data / "ocr"),
                Path("results"),
                args.seeds,
                args.ranker_size,
                MODEL_PATH if args.save_model else None,
            )
            print(evaluate.table(result))
    elif args.command == "extract":
        from PIL import Image

        from .predict import load_model, read_image

        try:
            image = Image.open(args.image)
            image.load()
        except OSError as error:  # missing file, or not an image
            raise SystemExit(f"cannot read {args.image}: {error}") from None
        print(json.dumps(read_image(image, load_model()), indent=2))
    else:
        import uvicorn

        from .web import create_app

        uvicorn.run(create_app(), host="127.0.0.1", port=args.port)


if __name__ == "__main__":
    main()
