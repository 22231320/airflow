import re
from typing import Dict, List, Optional

# Canonical logical fields we try to map CSV columns into
REQUIRED_FIELDS = [
	"ad_unit",
	"date",
	"impressions",
	"unfilled_impressions",
	"total_revenue",
	"ctr",
	"ad_requests",
	"fill_rate",
]

OPTIONAL_FIELDS = [
	"cpm",
	"cpc",
	"viewability",
	"device",
	"geo",
]

# Possible aliases exported by Google Ad Manager or common exports
POSSIBLE_ALIASES: Dict[str, List[str]] = {
	"ad_unit": [
		"ad unit",
		"ad unit name",
		"ad unit id",
		"ad unit (hierarchy)",
		"ad unit (id)",
	],
	"date": ["date", "day"],
	"impressions": [
		"total code served count",
		"impressions",
		"ad server impressions",
	],
	"unfilled_impressions": [
		"unfilled impressions",
		"unfilled ad requests",
		"unfilled",
	],
	"total_revenue": [
		"total revenue",
		"revenue",
		"estimated revenue",
		"ad server revenue",
		"revenue (usd)",
		"total revenue (usd)",
	],
	"ctr": ["total ctr", "ctr", "click-through rate", "click through rate"],
	"ad_requests": [
		"total ad requests",
		"ad requests",
		"requests",
		"ad server requests",
	],
	"fill_rate": ["total fill rate", "fill rate"],
	"cpm": ["cpm", "ecpm", "average ecpm"],
	"cpc": ["cpc"],
	"viewability": [
		"active view viewable rate",
		"viewability",
		"viewability rate",
		"active view viewable",
	],
	"device": ["device", "device category", "platform", "environment"],
	"geo": ["country", "country code", "geo", "country name", "region"],
}

_normalize_regex = re.compile(r"[^a-z0-9]")

def normalize_column_name(name: str) -> str:
	if name is None:
		return ""
	return _normalize_regex.sub("", name.strip().lower())


def build_alias_lookup() -> Dict[str, List[str]]:
	lookup: Dict[str, List[str]] = {}
	for logical, aliases in POSSIBLE_ALIASES.items():
		normalized_aliases = [normalize_column_name(a) for a in aliases]
		lookup[logical] = normalized_aliases
	return lookup


ALIAS_LOOKUP = build_alias_lookup()


def map_columns(frame_columns: List[str]) -> Dict[str, Optional[str]]:
	"""Map incoming CSV columns to our canonical logical fields.

	Returns a dict logical_field -> actual_column_name or None if not found.
	"""
	normalized_to_actual: Dict[str, str] = {
		normalize_column_name(col): col for col in frame_columns
	}
	mapping: Dict[str, Optional[str]] = {}
	for logical, normalized_aliases in ALIAS_LOOKUP.items():
		found: Optional[str] = None
		for cand in normalized_aliases:
			if cand in normalized_to_actual:
				found = normalized_to_actual[cand]
				break
		# heuristic: try keyword contains if exact not found
		if not found:
			for norm_col, actual in normalized_to_actual.items():
				for token in normalized_aliases:
					if token and token in norm_col:
						found = actual
						break
				if found:
					break
		mapping[logical] = found
	return mapping


def validate_required_columns(mapping: Dict[str, Optional[str]]) -> List[str]:
	"""Return list of missing logical fields."""
	missing: List[str] = []
	for field in REQUIRED_FIELDS:
		if not mapping.get(field):
			missing.append(field)
	return missing