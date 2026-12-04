import pytest
import json
import build_sentences
from build_sentences import (get_seven_letter_word, parse_json_from_file, choose_sentence_structure,
                              get_pronoun, get_article, get_word, fix_agreement, build_sentence, structures)


@pytest.fixture
def word_data():
    """Fake word lists with 26 entries each (A-Z). Each word encodes its index."""
    return {
        "adjectives":   [f"adj{i}" for i in range(26)],
        "nouns":        [f"noun{i}" for i in range(26)],
        "verbs":        [f"verb{i}" for i in range(26)],
        "adverbs":      [f"adv{i}" for i in range(26)],
        "prepositions": [f"prep{i}" for i in range(26)],
    }


# ---------- get_seven_letter_word ----------

def test_get_seven_letter_word_valid(monkeypatch):
    # Arrange
    monkeypatch.setattr("builtins.input", lambda _: "example")

    # Act
    result = get_seven_letter_word()

    # Assert
    assert result == "EXAMPLE"


def test_get_seven_letter_word_longer_word(monkeypatch):
    # Arrange
    monkeypatch.setattr("builtins.input", lambda _: "wonderful")

    # Act
    result = get_seven_letter_word()

    # Assert
    assert result == "WONDERFUL"


def test_get_seven_letter_word_mixed_case(monkeypatch):
    # Arrange
    monkeypatch.setattr("builtins.input", lambda _: "PyThOnIc")

    # Act
    result = get_seven_letter_word()

    # Assert
    assert result == "PYTHONIC"


def test_get_seven_letter_word_too_short_raises(monkeypatch):
    # Arrange
    monkeypatch.setattr("builtins.input", lambda _: "short")

    # Act + Assert
    with pytest.raises(ValueError):
        get_seven_letter_word()


def test_get_seven_letter_word_empty_raises(monkeypatch):
    # Arrange
    monkeypatch.setattr("builtins.input", lambda _: "")

    # Act + Assert
    with pytest.raises(ValueError):
        get_seven_letter_word()


# ---------- parse_json_from_file ----------

def test_parse_json_from_file_valid(tmp_path):
    # Arrange
    data = {"nouns": ["apple", "bear"], "verbs": ["run", "jump"]}
    good_file = tmp_path / "good.json"
    good_file.write_text(json.dumps(data))

    # Act
    result = parse_json_from_file(str(good_file))

    # Assert
    assert result == data


def test_parse_json_from_file_missing_raises(tmp_path):
    # Arrange
    missing_file = tmp_path / "does_not_exist.json"

    # Act + Assert
    with pytest.raises(FileNotFoundError):
        parse_json_from_file(str(missing_file))


def test_parse_json_from_file_invalid_json_raises(tmp_path):
    # Arrange
    bad_file = tmp_path / "bad.json"
    bad_file.write_text("{ this is not valid json ")

    # Act + Assert
    with pytest.raises(json.JSONDecodeError):
        parse_json_from_file(str(bad_file))


# ---------- choose_sentence_structure ----------

def test_choose_sentence_structure_returns_known_structure():
    # Act + Assert
    for _ in range(50):
        assert choose_sentence_structure() in structures


def test_choose_sentence_structure_uses_random_choice(monkeypatch):
    # Arrange
    monkeypatch.setattr(build_sentences.random, "choice", lambda seq: seq[-1])

    # Act
    result = choose_sentence_structure()

    # Assert
    assert result == structures[-1]


# ---------- get_pronoun ----------

def test_get_pronoun_returns_valid_pronoun():
    # Arrange
    valid = ["he", "she", "they", "I", "we"]

    # Act + Assert
    for _ in range(50):
        assert get_pronoun() in valid


def test_get_pronoun_uses_random_choice(monkeypatch):
    # Arrange
    monkeypatch.setattr(build_sentences.random, "choice", lambda seq: seq[0])

    # Act
    result = get_pronoun()

    # Assert
    assert result == "he"


# ---------- get_article ----------

def test_get_article_returns_valid_article():
    # Arrange
    valid = ["a", "the"]

    # Act + Assert
    for _ in range(50):
        assert get_article() in valid


def test_get_article_uses_random_choice(monkeypatch):
    # Arrange
    monkeypatch.setattr(build_sentences.random, "choice", lambda seq: seq[1])

    # Act
    result = get_article()

    # Assert
    assert result == "the"


# ---------- get_word ----------

def test_get_word_first_letter():
    # Arrange
    words = [f"word{i}" for i in range(26)]

    # Act
    result = get_word("A", words)

    # Assert
    assert result == "word0"


def test_get_word_middle_letter():
    # Arrange
    words = [f"word{i}" for i in range(26)]

    # Act
    result = get_word("M", words)

    # Assert
    assert result == "word12"


def test_get_word_last_letter():
    # Arrange
    words = [f"word{i}" for i in range(26)]

    # Act
    result = get_word("Z", words)

    # Assert
    assert result == "word25"


# ---------- fix_agreement ----------

def test_fix_agreement_returns_none():
    # Arrange
    sentence = ["he", "quickly", "run"]

    # Act
    result = fix_agreement(sentence)

    # Assert
    assert result is None


@pytest.mark.parametrize("pronoun", ["he", "she"])
def test_fix_agreement_he_she_add_s(pronoun):
    # Arrange
    sentence = [pronoun, "quickly", "run"]

    # Act
    fix_agreement(sentence)

    # Assert
    assert sentence == [pronoun, "quickly", "runs"]


@pytest.mark.parametrize("pronoun", ["they", "I", "we"])
def test_fix_agreement_other_pronouns_unchanged(pronoun):
    # Arrange
    sentence = [pronoun, "quickly", "run"]

    # Act
    fix_agreement(sentence)

    # Assert
    assert sentence == [pronoun, "quickly", "run"]


def test_fix_agreement_a_becomes_an_before_vowel():
    # Arrange
    sentence = ["a", "red", "apple"]

    # Act
    fix_agreement(sentence)

    # Assert
    assert sentence == ["an", "red", "apple"]


def test_fix_agreement_a_stays_a_before_consonant():
    # Arrange
    sentence = ["a", "red", "dog"]

    # Act
    fix_agreement(sentence)

    # Assert
    assert sentence == ["a", "red", "dog"]


def test_fix_agreement_the_at_start_adds_s():
    # Arrange
    sentence = ["the", "big", "dog", "quickly", "run"]

    # Act
    fix_agreement(sentence)

    # Assert
    assert sentence == ["the", "big", "dog", "quickly", "runs"]


def test_fix_agreement_the_not_at_start_unchanged():
    # Arrange
    sentence = ["they", "quickly", "run", "the", "big", "dog", "near", "a", "small", "cat"]
    expected = list(sentence)

    # Act
    fix_agreement(sentence)

    # Assert
    assert sentence == expected


def test_fix_agreement_multiple_rules():
    # Arrange
    sentence = ["she", "quickly", "run", "a", "old", "elephant", "near", "the", "big", "dog"]

    # Act
    fix_agreement(sentence)

    # Assert
    assert sentence == ["she", "quickly", "runs", "an", "old", "elephant", "near", "the", "big", "dog"]


# ---------- build_sentence ----------

def test_build_sentence_article_structure(monkeypatch, word_data):
    # Arrange: structure 0 starts with an article, so 'the' triggers rule 3
    monkeypatch.setattr(build_sentences, "get_article", lambda: "the")

    # Act
    result = build_sentence("ABCDEFG", structures[0], word_data)

    # Assert
    assert result == "The adj0 noun1 adv2 verb3s prep4 the adj5 noun6"


def test_build_sentence_pronoun_structure(monkeypatch, word_data):
    # Arrange
    monkeypatch.setattr(build_sentences, "get_pronoun", lambda: "they")
    monkeypatch.setattr(build_sentences, "get_article", lambda: "the")

    # Act
    result = build_sentence("ABCDEFG", structures[1], word_data)

    # Assert
    assert result == "They adv0 verb1 the adj2 noun3 prep4 the adj5 noun6"


def test_build_sentence_he_adds_s_to_verb(monkeypatch, word_data):
    # Arrange
    monkeypatch.setattr(build_sentences, "get_pronoun", lambda: "he")
    monkeypatch.setattr(build_sentences, "get_article", lambda: "the")

    # Act
    result = build_sentence("ABCDEFG", structures[1], word_data)

    # Assert
    assert result == "He adv0 verb1s the adj2 noun3 prep4 the adj5 noun6"


def test_build_sentence_a_becomes_an_before_vowel_noun(monkeypatch, word_data):
    # Arrange
    vowel_data = dict(word_data)
    vowel_data["nouns"] = [f"apple{i}" for i in range(26)]
    monkeypatch.setattr(build_sentences, "get_pronoun", lambda: "they")
    monkeypatch.setattr(build_sentences, "get_article", lambda: "a")

    # Act
    result = build_sentence("ABCDEFG", structures[1], vowel_data)

    # Assert
    assert result == "They adv0 verb1 an adj2 apple3 prep4 an adj5 apple6"


@pytest.mark.parametrize("structure", structures)
def test_build_sentence_general_properties(structure, word_data):
    # Arrange: structure 2 uses 8 seed letters, so use an 8-letter seed
    seed = "ABCDEFGH"

    # Act
    result = build_sentence(seed, structure, word_data)

    # Assert
    assert isinstance(result, str)
    assert result[0].isupper()
    assert len(result.split(" ")) == len(structure)


def test_build_sentence_seed_too_short_raises(word_data):
    # Arrange: structures[2] needs 8 seed letters, but only 7 are given
    seed = "ABCDEFG"

    # Act + Assert
    with pytest.raises(IndexError):
        build_sentence(seed, structures[2], word_data)