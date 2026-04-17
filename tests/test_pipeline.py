from __future__ import annotations

from pathlib import Path
import shutil
import sys
import unittest
import uuid

import cv2
import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = PROJECT_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from conversor_pdf import (
    convert_document_to_pdf,
    convert_documents_to_pdfs,
    discover_images,
    load_image,
    main,
    save_images_as_pdf,
)


def create_document_image() -> np.ndarray:
    image = np.full((900, 700, 3), 45, dtype=np.uint8)
    corners = np.array([[120, 120], [590, 80], [620, 780], [90, 820]], dtype=np.int32)
    cv2.fillConvexPoly(image, corners, (240, 240, 240))
    cv2.polylines(image, [corners], True, (20, 20, 20), 8)
    return image


class WorkspaceTempDir:
    def __init__(self) -> None:
        self.path: Path | None = None

    def __enter__(self) -> str:
        temp_root = PROJECT_ROOT / ".tmp_tests"
        temp_root.mkdir(exist_ok=True)
        self.path = temp_root / f"case_{uuid.uuid4().hex}"
        self.path.mkdir()
        return str(self.path)

    def __exit__(self, exc_type, exc, tb) -> None:
        if self.path and self.path.exists():
            shutil.rmtree(self.path, ignore_errors=True)


def workspace_tempdir() -> WorkspaceTempDir:
    temp_root = PROJECT_ROOT / ".tmp_tests"
    temp_root.mkdir(exist_ok=True)
    return WorkspaceTempDir()


class PipelineTests(unittest.TestCase):
    def test_loads_image_without_transforming_it(self) -> None:
        with workspace_tempdir() as tmp_dir:
            root = Path(tmp_dir)
            image_path = root / "doc.png"
            original = create_document_image()
            cv2.imwrite(str(image_path), original)

            loaded = load_image(image_path)

            self.assertEqual(loaded.shape, original.shape)

    def test_discovers_supported_images_in_stable_order(self) -> None:
        with workspace_tempdir() as tmp_dir:
            root = Path(tmp_dir)
            (root / "b.png").write_bytes(b"x")
            (root / "a.jpg").write_bytes(b"x")
            (root / "ignore.txt").write_text("noop", encoding="utf-8")

            found = discover_images(root)

            self.assertEqual([path.name for path in found], ["a.jpg", "b.png"])

    def test_generates_pdf_from_multiple_images(self) -> None:
        with workspace_tempdir() as tmp_dir:
            output_path = Path(tmp_dir) / "output.pdf"
            images = [create_document_image(), create_document_image()]

            save_images_as_pdf(images, output_path)

            self.assertTrue(output_path.exists())
            self.assertGreater(output_path.stat().st_size, 0)

    def test_converts_composed_document_from_multiple_files(self) -> None:
        with workspace_tempdir() as tmp_dir:
            root = Path(tmp_dir)
            output_path = root / "composed.pdf"
            first_image = root / "page_1.png"
            second_image = root / "page_2.png"
            cv2.imwrite(str(first_image), create_document_image())
            cv2.imwrite(str(second_image), create_document_image())

            generated = convert_document_to_pdf([first_image, second_image], output_path)

            self.assertEqual(generated, output_path.resolve())
            self.assertTrue(output_path.exists())
            self.assertGreater(output_path.stat().st_size, 0)

    def test_converts_multiple_documents_and_returns_pdf_paths(self) -> None:
        with workspace_tempdir() as tmp_dir:
            root = Path(tmp_dir)
            image_a = root / "doc_a.png"
            image_b1 = root / "doc_b_1.png"
            image_b2 = root / "doc_b_2.png"
            cv2.imwrite(str(image_a), create_document_image())
            cv2.imwrite(str(image_b1), create_document_image())
            cv2.imwrite(str(image_b2), create_document_image())

            generated = convert_documents_to_pdfs(
                [image_a, [image_b1, image_b2]],
                output_dir=root / "pdfs",
                output_names=["simples", "composto"],
            )

            self.assertEqual(len(generated), 2)
            self.assertTrue(all(path.exists() for path in generated))

    def test_cli_end_to_end_for_directory_input(self) -> None:
        with workspace_tempdir() as tmp_dir:
            root = Path(tmp_dir)
            image_path = root / "doc.png"
            output_path = root / "result.pdf"
            cv2.imwrite(str(image_path), create_document_image())

            exit_code = main([str(root), str(output_path)])

            self.assertEqual(exit_code, 0)
            self.assertTrue(output_path.exists())
            self.assertGreater(output_path.stat().st_size, 0)


if __name__ == "__main__":
    unittest.main()
