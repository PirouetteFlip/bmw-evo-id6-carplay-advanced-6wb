"""v1.6: the turn arrows' and lane arrows' size and look are fixed (the owner's decision, 2026-12-03, after the v1.6.01 drive: "good to
read"). src/hudart.h is pinned by its SHA-256: a change to tools/art, tools/hud_art.py or tools/hud_art_fit.py that changes the pictures
fails here on purpose. If a new look is wanted, agree it first, then update the hash."""
import hashlib, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIXED = 'a1158d7f0041bdcc026044175f32152404b438e6aa75b4bac38e17d776e4e468'


class HudArtFixed(unittest.TestCase):
    def test_pictures_unchanged(self):
        self.assertEqual(hashlib.sha256((ROOT / 'src' / 'hudart.h').read_bytes()).hexdigest(), FIXED)


if __name__ == '__main__':
    unittest.main()
