from pathlib import Path

import pytest

from sopr_scheme_gener.layouts.rod_system_1 import (
	RodSystem1LayoutBuilder,
	RodSystem1LayoutSettings,
)
from sopr_scheme_gener.scene import Group, Line, Rect, SceneIndex, TextMeasurement


class FixedTextMetrics:
	def measure(self, text, style):
		return TextMeasurement(len(text) * 8, 20, 15, 5)


def _task():
	return {
		"sections": [
			{"l": 1.5, "label": "", "label_height": 20, "dims": True},
			{"l": 1, "label": "", "label_height": 20, "dims": True},
			{"l": 1, "label": "", "label_height": 20, "dims": True},
		],
		"betsect": [
			{"l": 0, "A": 1, "F": "нет", "F2": "нет", "sharn": "нет"},
			{"l": 1, "A": 1, "F": "нет", "F2": "нет", "sharn": "нет"},
			{"l": 2, "A": 1, "F": "+", "F2": "нет", "sharn": "нет"},
			{"l": -2, "A": 1, "F": "нет", "F2": "нет", "sharn": "нет"},
		],
	}


def _index(scene):
	return SceneIndex(scene, FixedTextMetrics())


def test_default_rod_system_1_layout_has_stable_semantic_objects():
	scene = RodSystem1LayoutBuilder().build(
		_task(),
		RodSystem1LayoutSettings(400, 250, 125),
		FixedTextMetrics(),
		length_text=lambda value, suffix="l": "{}{}".format(value, suffix),
	)
	index = _index(scene)

	assert scene.viewport == Rect(0, 0, 400, 250)
	assert index.get("base/body") is not None
	assert all(index.get("dimension/{}".format(i)) is not None for i in range(3))
	assert index.get("rod/1").metadata_value("kind") == "rod"
	assert index.get("rod/2/fixed-end") is not None
	assert index.get("rod/3/text/full") is not None
	assert index.get("force/2").metadata_value("direction") == "+"


def test_rod_system_1_layout_covers_configurable_features():
	task = {
		"sections": [
			{"l": 1, "label": "\\alpha", "label_height": 20, "dims": False},
			{"l": 2, "label": "B", "label_height": -30, "dims": True},
		],
		"betsect": [
			{
				"l": 0,
				"A": 1,
				"lbl": "N0",
				"F": "-",
				"Ftxt": "F0",
				"F2": "нет",
				"sharn": "1",
			},
			{
				"l": 1,
				"A": 2,
				"lbl": "R1",
				"F": "+",
				"Ftxt": "F1",
				"F2": "+",
				"F2txt": "Q1",
				"zazor": True,
				"zazor_txt": "\\Delta",
				"sharn": "2",
				"sterzn_text1": "upper",
				"sterzn_text2": "lower",
				"sterzn_text_horizontal": False,
				"sterzn_text_alt": True,
				"sterzn_text_off": 3,
			},
			{
				"l": -1,
				"A": 3,
				"lbl": "R2",
				"F": "-",
				"Ftxt": "F2",
				"F2": "-",
				"F2txt": "Q2",
				"zazor": False,
				"sharn": "нет",
				"sterzn_text_horizontal": True,
				"sterzn_text_alt": False,
			},
		],
	}
	scene = RodSystem1LayoutBuilder().build(
		task,
		RodSystem1LayoutSettings(
			400,
			250,
			125,
			left_support="1",
			right_support="2",
			highlighted_node=1,
		),
		FixedTextMetrics(),
		text_transform=lambda value: value.replace("\\alpha", "α").replace(
			"\\Delta", "Δ"
		),
	)
	index = _index(scene)

	assert index.get("dimension/0") is None
	assert index.get("dimension/1") is not None
	assert index.get("section/0/label") is not None
	assert index.get("node/0/label") is not None
	assert index.get("node/0/support").metadata_value("support_type") == "1"
	assert index.get("node/1/support").metadata_value("support_type") == "2"
	assert index.get("rod/1/gap/text") is not None
	assert index.get("rod/1/text/first") is not None
	assert index.get("rod/1/text/second") is not None
	assert index.get("rod-force/1").metadata_value("direction") == "+"
	assert index.get("rod-force/2").metadata_value("direction") == "-"
	assert index.get("section/0/label").metadata_value("record") == "sections"
	assert index.get("rod/1/label").metadata_value("offset") == "rod_label"
	assert index.get("force/1/text").metadata_value("offset") == "force_text"
	assert (
		index.get("rod-force/1/text").metadata_value("offset")
		== "rod_force_text"
	)
	assert index.get("endpoint/left/support") is not None
	assert index.get("endpoint/right/support") is not None
	assert isinstance(index.get("rod/2").item, Group)
	assert index.get("rod/2").item.antialias is False


def test_rod_system_1_layout_rejects_inconsistent_documents():
	task = _task()
	task["betsect"].pop()

	with pytest.raises(ValueError, match="inconsistent"):
		RodSystem1LayoutBuilder().build(
			task,
			RodSystem1LayoutSettings(400, 250, 125),
			FixedTextMetrics(),
		)


def test_rod_label_leader_keeps_its_object_anchor_when_label_moves():
	task = _task()
	task["betsect"][1]["lbl"] = "R"
	base = RodSystem1LayoutBuilder().build(
		task,
		RodSystem1LayoutSettings(400, 250, 125),
		FixedTextMetrics(),
	)
	task["betsect"][1]["rod_label_offset_x"] = 24
	task["betsect"][1]["rod_label_offset_y"] = -11
	moved = RodSystem1LayoutBuilder().build(
		task,
		RodSystem1LayoutSettings(400, 250, 125),
		FixedTextMetrics(),
	)

	base_group = _index(base).get("rod/1/label").item
	moved_group = _index(moved).get("rod/1/label").item
	base_leader = base_group.children[-1]
	moved_leader = moved_group.children[-1]

	assert isinstance(base_leader, Line)
	assert isinstance(moved_leader, Line)
	assert moved_leader.start == base_leader.start
	assert moved_leader.end.x == pytest.approx(base_leader.end.x + 24)
	assert moved_leader.end.y == pytest.approx(base_leader.end.y - 11)


def test_rod_system_1_has_no_legacy_subject_painting_path():
	root = Path(__file__).resolve().parents[1]
	layout_source = (
		root / "sopr_scheme_gener" / "layouts" / "rod_system_1.py"
	).read_text(encoding="utf-8")
	widget_source = (root / "tasks" / "rod_system_1.py").read_text(
		encoding="utf-8"
	)

	assert "PyQt" not in layout_source
	assert "QPainter" not in layout_source
	assert "paintool" not in layout_source
	for forbidden in (
		"paintool.dimlines",
		"paintool.draw_",
		"paintool.common_arrow",
		"paintool.zadelka",
		"elements.draw_",
		"self.painter.draw",
	):
		assert forbidden not in widget_source


@pytest.mark.parametrize("direction, sign", [("+", -1), ("-", 1)])
def test_custom_force_length_preserves_arrow_heads_and_label_offsets(direction, sign):
	task = _task()
	task["betsect"][2].update(
		F=direction, Ftxt="P", F2=direction, F2txt="Q", force_text_offset_y=7
	)
	scene = RodSystem1LayoutBuilder().build(
		task,
		RodSystem1LayoutSettings(400, 250, 125, force_arrow_length=42),
		FixedTextMetrics(),
	)
	index = _index(scene)
	arrow = index.get("force/2").item.children[0]
	pair = index.get("rod-force/2").item.children[:2]
	for item in (arrow, *pair):
		assert item.end.y - item.start.y == pytest.approx(sign * 42)
		assert item.head_length == 14
	text = index.get("force/2/text").item
	assert text.position.y == pytest.approx((arrow.start.y + arrow.end.y) / 2 + 5 + 7)


def test_negative_dimension_level_does_not_reverse_forces_or_move_their_labels():
	task = _task()
	task["betsect"][2].update(Ftxt="P", F2="+", F2txt="Q")
	task["betsect"][3].update(F="-", Ftxt="R")

	def render(level):
		return _index(RodSystem1LayoutBuilder().build(
			task,
			RodSystem1LayoutSettings(400, 250, 125, dimension_level=level),
			FixedTextMetrics(),
		))

	positive = render(80)
	negative = render(-80)
	for object_id in ("force/2", "force/3", "rod-force/2"):
		assert negative.get(object_id).item == positive.get(object_id).item


@pytest.mark.parametrize("level", [0, 22])
def test_automatic_force_length_handles_zero_clearance(level):
	task = _task()
	task["betsect"][3].update(F="-")
	scene = RodSystem1LayoutBuilder().build(
		task,
		RodSystem1LayoutSettings(400, 250, 125, dimension_level=level),
		FixedTextMetrics(),
	)
	index = _index(scene)
	for node in (2, 3):
		arrow = index.get("force/{}".format(node)).item.children[0]
		assert abs(arrow.end.y - arrow.start.y) >= arrow.head_length


def test_long_force_below_base_stays_visible_with_dimensions_above():
	task = _task()
	task["betsect"][3]["l"] = 0
	scene = RodSystem1LayoutBuilder().build(
		task,
		RodSystem1LayoutSettings(400, 250, 125, dimension_level=-80, force_arrow_length=90),
		FixedTextMetrics(),
	)
	arrow = _index(scene).get("force/2").item.children[0]
	assert arrow.start.y - arrow.end.y == pytest.approx(90)
	assert arrow.start.y < 250
