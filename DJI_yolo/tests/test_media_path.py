"""在 DJI_yolo 目录运行：python -m unittest discover -s tests -t ."""
import tempfile
import unittest
from pathlib import Path

from app01.utils.media_path import resolve_media_path


class ResolveMediaPathTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name).resolve()

    def test_normal_path(self):
        parts = ('2025-01-01', '10时00分00秒-10时05分00秒', '关键帧图片', 'a.jpg')
        self.assertEqual(resolve_media_path(self.root, *parts), self.root.joinpath(*parts))

    def test_rejects_traversal(self):
        for bad in ('..', '.', '', '../x', '/etc', '..\\x', 'a/../../x', 'a\0'):
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                resolve_media_path(self.root, '2025-01-01', bad)

    def test_rejects_symlink_outside_root(self):
        try:
            (self.root / 'link').symlink_to(self.root.parent)
        except OSError:
            self.skipTest('当前系统不允许创建符号链接')
        with self.assertRaises(ValueError):
            resolve_media_path(self.root, 'link')


if __name__ == '__main__':
    unittest.main()
