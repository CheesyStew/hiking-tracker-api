import pytest
from main import Hike, add_hike, filter_hikes_by_difficulty, list_hikes, update_hike, delete_hike, get_yearly_stats, summary , filter_hikes_by_year , filter_hikes_by_difficulty

# ── HIKE CLASS TESTS ──────────────────────────────────────────

def test_hike_valid():
    h = Hike("mount everest", "20260407", "hard")
    assert h.name == "mount everest"
    assert h.difficulty == "hard"
    assert h.date == "20260407"

def test_hike_empty_name():
    with pytest.raises(ValueError):
        Hike("", "20260407", "easy")

def test_hike_blank_name():
    with pytest.raises(ValueError):
        Hike("   ", "20260407", "easy")

def test_hike_invalid_difficulty():
    with pytest.raises(ValueError):
        Hike("trail", "20260407", "extreme")

def test_hike_invalid_date_letters():
    with pytest.raises(ValueError):
        Hike("trail", "abcdefgh", "easy")

def test_hike_invalid_date_short():
    with pytest.raises(ValueError):
        Hike("trail", "2026", "easy")

def test_hike_year_property():
    h = Hike("trail", "20260407", "easy")
    assert h.year == 2026

def test_hike_formatted_date_property():
    h = Hike("trail", "20260407", "easy")
    assert h.formatted_date == "2026-04-07"

# ── FILE FUNCTION TESTS (using temp CSV) ─────────────────────

# This fixture creates a temporary CSV path and patches the
# global CSV_FILE so tests don't touch your real hikes.csv

@pytest.fixture(autouse=True)
def temp_csv(tmp_path, monkeypatch):
    test_file = str(tmp_path / "test_hikes.csv")
    import main as project
    monkeypatch.setattr(project, "CSV_FILE", test_file)
    yield test_file

def test_add_hike_returns_true():
    assert add_hike("blue hills", "20260407", "easy") == True

def test_add_hike_appears_in_list():
    add_hike("blue hills", "20260407", "easy")
    hikes = list_hikes()
    assert len(hikes) == 1
    assert hikes[0].name == "blue hills"

def test_add_hike_invalid_raises():
    with pytest.raises(ValueError):
        add_hike("", "20260407", "easy")

def test_list_hikes_empty():
    hikes = list_hikes()
    assert hikes == []

def test_list_hikes_multiple():
    add_hike("trail one", "20260407", "easy")
    add_hike("trail two", "20260408", "hard")
    hikes = list_hikes()
    assert len(hikes) == 2

def test_update_hike_returns_true():
    add_hike("blue hills", "20260407", "easy")
    result = update_hike("blue hills", "20260408", "hard")
    assert result == True

def test_update_hike_updates_correctly():
    add_hike("blue hills", "20260407", "easy")
    update_hike("blue hills", "20260408", "hard")
    hikes = list_hikes()
    assert hikes[0].difficulty == "hard"
    assert hikes[0].date == "20260408"

def test_update_hike_not_found():
    add_hike("blue hills", "20260407", "easy")
    result = update_hike("fake trail", "20260408", "hard")
    assert result == False

def test_delete_hike_returns_true():
    add_hike("blue hills", "20260407", "easy")
    result = delete_hike("blue hills")
    assert result == True

def test_delete_hike_removes_from_list():
    add_hike("blue hills", "20260407", "easy")
    delete_hike("blue hills")
    assert list_hikes() == []

def test_delete_hike_not_found():
    result = delete_hike("nonexistent trail")
    assert result == False

def filter_hikes_by_difficulty_invalid_difficulty():
    with pytest.raises(ValueError):
        filter_hikes_by_difficulty("extreme")

def test_filter_hikes_by_difficulty_correct():
    add_hike("trail one", "20260407", "easy")
    add_hike("trail two", "20260408", "hard")
    add_hike("trail three", "20260409", "easy")
    filtered = filter_hikes_by_difficulty("easy")
    assert len(filtered["Hikes"]) == 2
    assert filtered["Hikes"][0]["Difficulty"] == "easy"
    assert filtered["Hikes"][1]["Difficulty"] == "easy"

def test_filter_hikes_by_difficulty_empty():
    add_hike("trail one", "20260407", "easy")
    filtered = filter_hikes_by_difficulty("hard")
    assert filtered["Count"] == 0

def test_filter_hikes_by_year_invalid_year():
    add_hike("trail one", "20260407", "easy")
    with pytest.raises(ValueError):
        filter_hikes_by_year("twenty twenty six")  

def test_filter_hikes_by_year_no_hikes():
    add_hike("trail one", "20260407", "easy")
    stats = filter_hikes_by_year("1999")
    assert stats["Count"] == 0

def test_filter_hikes_by_year_multiple_hikes():
    add_hike("trail one", "20260407", "easy")
    add_hike("trail two", "20260408", "hard")
    add_hike("trail three", "20260409", "moderate")
    add_hike("trail four", "20220409", "moderate")
    stats = filter_hikes_by_year("2026")
    assert stats["Count"] == 3

def test_get_yearly_stats_valid_year():
    add_hike("trail one", "20260407", "easy")
    stats = get_yearly_stats(2026)  
    assert stats["Year"] == 2026
    
def test_get_yearly_stats_correct_count():
    add_hike("trail one", "20260407", "easy")
    add_hike("trail two", "20260408", "hard")
    add_hike("trail three", "20250101", "moderate")
    stats = get_yearly_stats(2026)
    assert stats["Yearly Hikes Count"] == 2

def test_get_yearly_stats_difficulty_count():
    add_hike("trail one", "20260407", "easy")
    add_hike("trail two", "20260408", "hard")
    stats = get_yearly_stats(2026)
    assert stats["Difficulty Count"]["easy"] == 1
    assert stats["Difficulty Count"]["hard"] == 1

def test_get_yearly_stats_empty_year():
    stats = get_yearly_stats(1999)
    assert stats["Yearly Hikes Count"] == 0

def test_get_yearly_stats_date_format():
    add_hike("trail one", "20260407", "easy")
    stats = get_yearly_stats(2026)
    assert stats["Hikes"][0]["Date"] == "2026-04-07"
    assert stats["Hikes"][0]["Name"] == "trail one"

def test_summary_total_count():
    add_hike("trail one", "20260407", "easy")
    add_hike("trail two", "20260408", "hard")
    s = summary()
    assert s["Total Hikes Count"] == 2

def test_summary_difficulty_count():
    add_hike("trail one", "20260407", "easy")
    add_hike("trail two", "20260408", "easy")
    s = summary()
    assert s["Difficulty Count"]["easy"] == 2

def test_summary_empty():
    s = summary()
    assert s["Total Hikes Count"] == 0
    assert s["Difficulty Count"] == {"easy": 0, "moderate": 0, "hard": 0}

def test_summary_date_format():
    add_hike("trail one", "20260407", "easy")
    s = summary()
    assert s["Total Hikes"][0]["Date"] == "2026-04-07"
    assert s["Total Hikes"][0]["Name"] == "trail one"
    

