"""Simple CLI app to convert PowerPoint files (.ppt/.pptx) into PDF.

The app uses LibreOffice ("soffice" / "libreoffice") or unoconv if available.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
from pathlib import Path

SUPPORTED_EXTENSIONS = {".ppt", ".pptx"}


class ConversionError(RuntimeError):
    """Raised when conversion cannot be completed."""


def _resolve_converter() -> list[str]:
    """Return the command prefix for an installed converter."""
    for binary in ("soffice", "libreoffice"):
        if shutil.which(binary):
            return [binary, "--headless", "--convert-to", "pdf"]

    if shutil.which("unoconv"):
        return ["unoconv", "-f", "pdf"]

    raise ConversionError(
        "No supported converter found. Install LibreOffice or unoconv first."
    )


def convert_ppt_to_pdf(
    input_file: str | Path,
    output_dir: str | Path | None = None,
    timeout_seconds: int = 120,
) -> Path:
    """Convert a .ppt or .pptx file to PDF and return the output path."""
    source = Path(input_file).expanduser().resolve()
    if not source.exists() or not source.is_file():
        raise ConversionError(f"Input file does not exist: {source}")

    if source.suffix.lower() not in SUPPORTED_EXTENSIONS:
        raise ConversionError(
            f"Unsupported extension '{source.suffix}'. Use .ppt or .pptx."
        )

    target_dir = Path(output_dir).expanduser().resolve() if output_dir else source.parent
    target_dir.mkdir(parents=True, exist_ok=True)

    converter = _resolve_converter()

    if converter[0] == "unoconv":
        command = [*converter, "-o", str(target_dir), str(source)]
    else:
        command = [*converter, "--outdir", str(target_dir), str(source)]

    try:
        result = subprocess.run(
            command,
            check=True,
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
        )
    except subprocess.TimeoutExpired as exc:
        raise ConversionError(
            f"Conversion timed out after {timeout_seconds} seconds."
        ) from exc
    except subprocess.CalledProcessError as exc:
        stderr = (exc.stderr or "").strip()
        stdout = (exc.stdout or "").strip()
        details = stderr or stdout or "Unknown converter error."
        raise ConversionError(f"Conversion failed: {details}") from exc

    output_file = target_dir / f"{source.stem}.pdf"
    if not output_file.exists():
        output = (result.stdout or "").strip()
        error = (result.stderr or "").strip()
        raise ConversionError(
            "Converter did not produce expected output file "
            f"'{output_file}'. stdout='{output}' stderr='{error}'"
        )

    return output_file


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Convert a PowerPoint file (.ppt/.pptx) to PDF."
    )
    parser.add_argument("input", help="Path to the input .ppt or .pptx file")
    parser.add_argument(
        "-o",
        "--output-dir",
        help="Directory where the generated PDF will be saved (default: same as input)",
    )
    parser.add_argument(
        "--timeout",
        type=int,
        default=120,
        help="Max seconds to wait for conversion (default: 120)",
    )
    return parser


def main() -> int:
    parser = _build_parser()
    args = parser.parse_args()

    try:
        pdf_path = convert_ppt_to_pdf(args.input, args.output_dir, args.timeout)
    except ConversionError as exc:
        print(f"Error: {exc}")
        return 1

    print(f"PDF created successfully: {pdf_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
