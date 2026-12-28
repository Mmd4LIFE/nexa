from app.services.bot_personas import FALLBACKS, FRAMES, frame_for
from app.services.seed_bots import BOTS


def test_every_seed_bot_has_a_frame():
    for spec in BOTS:
        assert spec["tg"] in FRAMES
        assert spec["tg"] in FALLBACKS
        text = frame_for(spec["tg"], spec["name"], spec["headline"], spec["bio"])
        assert spec["name"].split()[0] in text
        assert "Never say you are an AI" in text
        assert "No markdown" in text
