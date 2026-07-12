import logging
import re
from typing import List, Dict, Any, Set

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Define groups and their keywords for matching
GROUP_MAPPINGS = {
    "put support": ["put support", "support"],
    "call resistance": ["call resistance", "resistance"],
    "gex": ["gex"],
    "1d": ["1d", "max", "min"],
    "blind spots": ["blind spot", "bl"],
    "0dte": ["0dte", "odte"],
    "gamma wall": ["gamma wall", "wall"],
    "hvl": ["hvl"],
}

# Define related group pairs that must be excluded together
RELATED_GROUPS = {
    "call resistance": "put support",
    "put support": "call resistance",
    "1d max": "1d min",
    "1d min": "1d max",
}

def get_related_groups(group: str) -> Set[str]:
    """
    Get all groups that must be excluded together with the given group.

    Args:
        group: The group name

    Returns:
        A set of group names that must be excluded together
    """
    related = set()

    # Check if this group has a direct related group
    if group in RELATED_GROUPS:
        related.add(RELATED_GROUPS[group])

    # Special handling for GEX groups - if a GEX number is excluded,
    # all tickers with that GEX number must be excluded
    if group.startswith("gex "):
        # This ensures all GEX groups with the same number are related
        related.add(group)  # Add itself to ensure consistency

    return related


def apply_group_exclusions(levels: List[Dict[str, Any]], excluded_groups: Set[str]) -> Set[str]:
    """
    Apply group exclusion logic - when a group is excluded, related groups must also be excluded.

    Args:
        levels: List of levels with groups assigned
        excluded_groups: Set of groups to exclude

    Returns:
        Updated set of excluded groups including related groups
    """
    updated_exclusions = set(excluded_groups)

    # For each excluded group, add its related groups
    for group in list(excluded_groups):
        related = get_related_groups(group)
        updated_exclusions.update(related)

    return updated_exclusions


def standardize_level_name(level_name: str) -> str:
    """
    Standardizes the capitalization of level names.
    """
    level_name_lower = level_name.lower()

    # BL levels should be uppercase
    if level_name_lower.startswith('bl'):
        return level_name.upper()

    # HVL should be uppercase
    if level_name_lower == 'hvl' or level_name_lower.startswith('hvl '):
        return 'HVL' if level_name_lower == 'hvl' else 'HVL ' + level_name[4:]
    
    # Special trading terms should be title case
    special_terms = ['gamma wall', 'call resistance', 'put support']
    for term in special_terms:
        if level_name_lower.startswith(term):
            return term.title()

    # GEX levels should be uppercase
    if level_name_lower.startswith('gex'):
        return level_name.upper()

    # 1D levels should be title case
    if level_name_lower.startswith('1d'):
        return level_name.title()

    # Handle combined names with 0DTE
    if '0dte' in level_name_lower:
        if 'wall' in level_name_lower:
            return "Gamma Wall 0DTE"
        elif 'hvl' in level_name_lower:
            return "HVL 0DTE"
        elif 'resistance' in level_name_lower:
            return "Call Resistance 0DTE"
        elif 'support' in level_name_lower:
            return "Put Support 0DTE"

    return level_name


def group_levels(levels: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Applies a grouping algorithm to a list of levels based on their names AND tickers.

    The level ``ticker`` is the target analysis ticker (NQ/ES/YM).
    ``source_ticker`` is metadata from the image header and is used in group names.

    Args:
        levels: A list of level dictionaries from the database.

    Returns:
        A list of the same levels, with the 'group' key updated based on the grouping logic.
    """
    logger.info("Applying ticker-aware grouping logic...")

    if not levels:
        logger.info("No levels to group.")
        return levels

    # Remove duplicates from the same image and across images
    seen = set()
    unique_levels = []
    for level in levels:
        # Only remove an exact duplicate from the same source image. Equal levels
        # from different source tables are separate confirmations and must survive.
        key = (
            level.get("source_image", ""),
            (level.get("source_ticker") or level.get("ticker", "UNKNOWN")).upper(),
            level.get("name", "").lower(),
            float(level.get("value", 0)),
        )
        if key not in seen:
            seen.add(key)
            unique_levels.append(level)

    levels = unique_levels

    for level in levels:
        # Fix partial level names before processing
        from .image_service import fix_partial_level_names
        level_name = fix_partial_level_names(level.get("name", ""))
        level["name"] = level_name  # Update the level name with the fixed version
        level_name = level_name.lower()
        assigned_group = "uncategorized"

        # Group names retain the SOURCE ticker, while level.ticker remains the
        # TARGET analysis ticker used by the ticker tabs and zone rules.
        ticker = (level.get("source_ticker") or level.get("ticker", "UNKNOWN")).upper()
        ticker_prefix = ticker.lower()

        # Special handling for BL (Blind Spot) levels first
        if level_name.startswith('bl'):
            # Handle the OCR error case where "BL [number]" became "BL OCR_ERROR"
            if level_name == 'bl ocr_error':
                # This was originally a "BL /" that we converted to "BL OCR_ERROR" in image_service.py
                # We need to determine what the actual number should be based on other blind spots in the same ticker
                # For now, we'll just assign it to the blind spots group and handle the name later
                level["name"] = "BL OCR_ERROR_PLACEHOLDER"  # Will be handled below
                assigned_group = f"{ticker_prefix} blind spots"
            else:
                # BL levels should be grouped by ticker
                assigned_group = f"{ticker_prefix} blind spots"
        else:
            # Check other group mappings
            for group, keywords in GROUP_MAPPINGS.items():
                if group == "blind spots":
                    continue  # Already handled above
                for keyword in keywords:
                    if re.search(r'\b' + keyword + r'\b', level_name, re.IGNORECASE):
                        if group == "gex":
                            # Handle numbered GEX groups - also handle just numbers after GEX
                            match = re.search(r'gex\s*(\d+)', level_name, re.IGNORECASE)
                            if match:
                                assigned_group = f"{ticker_prefix} gex {match.group(1)}"
                            else:
                                # Check if there's just a number after GEX without space
                                match = re.search(r'gex(\d+)', level_name, re.IGNORECASE)
                                if match:
                                    assigned_group = f"{ticker_prefix} gex {match.group(1)}"
                                else:
                                    assigned_group = f"{ticker_prefix} gex"
                        elif group == "1d":
                            if level_name == "max" or "1d max" in level_name:
                                assigned_group = f"{ticker_prefix} 1d max"
                            elif level_name == "min" or "1d min" in level_name:
                                assigned_group = f"{ticker_prefix} 1d min"
                            else:
                                assigned_group = f"{ticker_prefix} 1d"
                        else:
                            # Include ticker in all group names
                            assigned_group = f"{ticker_prefix} {group}"
                        break
                if assigned_group != "uncategorized":
                    break

        # Special handling for combined groups (e.g., "Wall ODTE", "HVL ODTE")
        # Check these before final assignment, regardless of current assigned_group
        if "wall" in level_name and ("odte" in level_name or "0dte" in level_name):
            assigned_group = f"{ticker_prefix} gamma wall 0dte"
            # Update the level name to the proper format
            level["name"] = "Gamma Wall 0DTE"
        elif "hvl" in level_name and ("odte" in level_name or "0dte" in level_name):
            assigned_group = f"{ticker_prefix} hvl 0dte"
            # Update the level name to the proper format
            level["name"] = "HVL 0DTE"
        elif "resistance" in level_name and ("odte" in level_name or "0dte" in level_name):
            assigned_group = f"{ticker_prefix} call resistance 0dte"
            # Update the level name to the proper format
            level["name"] = "Call Resistance 0DTE"
        elif "support" in level_name and ("odte" in level_name or "0dte" in level_name):
            assigned_group = f"{ticker_prefix} put support 0dte"
            # Update the level name to the proper format
            level["name"] = "Put Support 0DTE"
        elif "0dte" in level_name or "odte" in level_name:
            # Standalone 0DTE - this shouldn't happen if OCR is working correctly
            # Try to determine what type of 0DTE it is based on nearby levels
            assigned_group = f"{ticker_prefix} 0dte"
            # Don't override the name - let it remain as is from OCR

        level["group"] = assigned_group
        logger.debug(f"Assigned level '{level['name']}' (ticker={ticker}) to group '{assigned_group}'")

    # After grouping, fix the OCR error blind spot levels by determining appropriate numbers
    # Group levels by ticker and group to identify missing blind spot numbers
    try:
        ticker_blind_spots = {}
        for level in levels:
            group = level.get("group", "")
            name = level.get("name", "")
            ticker = (level.get("source_ticker") or level.get("ticker", "UNKNOWN")).upper()

            if "blind spots" in group and name.startswith("BL"):
                # Extract the blind spot number if it exists
                bs_match = re.search(r'BL\s*(\d+)', name)
                if bs_match:
                    bs_num = int(bs_match.group(1))
                    if ticker not in ticker_blind_spots:
                        ticker_blind_spots[ticker] = set()
                    ticker_blind_spots[ticker].add(bs_num)

        # Now replace the placeholders with actual blind spot numbers
        for level in levels:
            if level.get("name") == "BL OCR_ERROR_PLACEHOLDER":
                ticker = (level.get("source_ticker") or level.get("ticker", "UNKNOWN")).upper()
                if ticker in ticker_blind_spots:
                    # Find which blind spot number is missing from the expected range 1-10
                    existing_numbers = ticker_blind_spots[ticker]
                    # Look for the first missing number in the range 1-10
                    found = False
                    for i in range(1, 11):
                        if i not in existing_numbers:
                            level["name"] = f"BL {i}"
                            ticker_blind_spots[ticker].add(i)  # Add to set so it's not reused
                            found = True
                            break
                    if not found:
                        # All numbers 1-10 are taken, use the next available
                        next_num = max(existing_numbers) + 1 if existing_numbers else 1
                        level["name"] = f"BL {next_num}"
                        ticker_blind_spots[ticker].add(next_num)
                else:
                    # This ticker doesn't have any other blind spots, start with 1
                    level["name"] = "BL 1"
                    if ticker not in ticker_blind_spots:
                        ticker_blind_spots[ticker] = set()
                    ticker_blind_spots[ticker].add(1)

    except Exception as e:
        logger.error(f"Error processing blind spot number assignment: {e}")

    for level in levels:
        level["name"] = standardize_level_name(level["name"])

    logger.info(f"Grouping complete. Processed {len(levels)} levels.")
    return levels


def filter_levels_by_groups(levels: List[Dict[str, Any]], excluded_groups: Set[str]) -> List[Dict[str, Any]]:
    """
    Filter out levels that belong to excluded groups.

    Args:
        levels: List of levels with groups assigned
        excluded_groups: Set of groups to exclude

    Returns:
        Filtered list of levels excluding those in excluded groups
    """
    # Apply related group logic first
    updated_exclusions = apply_group_exclusions(levels, excluded_groups)

    # Filter out levels in excluded groups
    filtered_levels = [
        level for level in levels
        if level.get("group", "uncategorized") not in updated_exclusions
    ]

    logger.info(f"Filtered {len(levels) - len(filtered_levels)} levels from {len(levels)} total levels")
    return filtered_levels
