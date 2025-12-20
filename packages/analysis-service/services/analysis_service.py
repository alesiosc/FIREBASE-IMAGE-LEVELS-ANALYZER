import logging
from typing import List, Dict, Any
import statistics
import numpy as np
import re

# Set up logging
logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)


def analyze_levels(levels: List[Dict[str, Any]], excluded_groups: List[str] = None, included_groups: List[str] = None, zone_threshold: float = 3.0, grouping_algorithm: str = "default") -> Dict[str, Any]:
    """
    Performs comprehensive analysis on a list of levels, organizing them into zones
    and providing tier classifications.

    Args:
        levels: A list of level dictionaries from the database.
        excluded_groups: A list of group names to exclude from analysis.
        included_groups: A list of group names to include in the analysis.
        zone_threshold: The threshold value for grouping nearby levels
        grouping_algorithm: Which grouping algorithm to use ("default", "tradingview", etc.)

    Returns:
        A dictionary containing the analysis results in the desired format.
    """
    logger.info("INFO:     Performing analysis...")
    logger.debug(f"DEBUG:    Analyzing {len(levels)} levels")

    # Filter out excluded groups if excluded_groups list is provided
    if excluded_groups:
        levels = [level for level in levels if level.get('group') not in excluded_groups]
        logger.info(f"INFO:     Filtering out excluded groups. {len(levels)} levels remaining.")

    # Filter by included groups if included_groups list is provided
    # Use partial string matching to handle cases where DB groups have ticker prefixes but UI requests generic names
    if included_groups:
        filtered_levels_temp = []
        for level in levels:
            level_group = level.get('group', '').lower()
            for requested_group in included_groups:
                requested_lower = requested_group.lower()
                # Check for exact match or if requested group is part of the level's group name
                if requested_lower == level_group or requested_lower in level_group:
                    filtered_levels_temp.append(level)
                    break
        levels = filtered_levels_temp
        logger.info(f"INFO:     Filtering by included groups. {len(levels)} levels remaining.")

    filtered_levels = levels
    logger.debug(f"DEBUG:    {len(filtered_levels)} levels remaining after filtering")

    # Handle empty case
    if not filtered_levels:
        logger.info("INFO:     No levels to analyze")
        return {
            "total_levels": 0,
            "zones": [],
            "summary_string": "",
            "detailed_output": "",
            "summary": "No levels to analyze."
        }

    # Perform zone analysis
    logger.debug("DEBUG:    Performing zone analysis...")
    analysis_results = perform_zone_analysis(filtered_levels, zone_threshold, grouping_algorithm)

    logger.info(f"INFO:     Analysis complete. {len(filtered_levels)} levels analyzed.")
    return analysis_results

def perform_zone_analysis(levels: List[Dict[str, Any]], zone_threshold: float = 3.0, grouping_algorithm: str = "default") -> Dict[str, Any]:
    """
    Organizes levels into zones and assigns tier classifications using a specified algorithm.

    Args:
        levels: A list of level dictionaries to analyze.
        zone_threshold: The threshold value for grouping nearby levels
        grouping_algorithm: Which grouping algorithm to use ("default", "tradingview", etc.)

    Returns:
        A dictionary containing zone analysis results.
    """
    logger.debug(f"DEBUG:    Performing zone analysis on {len(levels)} levels using {grouping_algorithm} algorithm")

    # Sort levels by value
    sorted_levels = sorted(levels, key=lambda x: x['value'])

    # Add handling for combined groups
    def get_tier(level):
        group = level.get('group', '').lower()
        name = level.get('name', '').lower()

        # Check if it's a 0DTE level (all 0DTE levels are T2)
        if '0dte' in name or 'odte' in name or '0dte' in group or 'odte' in group:
            return 'T2'

        # Check group first - blind spots need to be checked before other 'bl' patterns
        elif 'blind spot' in group:
            return 'O2'
        elif 'blind' in group and 'spot' in group:
            return 'O2'
        elif re.search(r'\bBL\b|\bblind', group.lower()):  # Check for "BL" patterns like "SPY BL", "BL 1", etc. using regex
            return 'O2'
        elif 'call resistance' in group:
            return 'T1'
        elif 'put support' in group:
            return 'T1'
        elif '1d max' in group:
            return 'T1'
        elif '1d min' in group:
            return 'T1'
        elif 'hvl' in group:
            return 'T1'
        elif 'gamma wall' in group:
            return 'T1'  # Gamma wall without 0DTE is T1
        elif group.startswith('gex'):
            return 'O1'

        # Check name as fallback - blind spots need to be checked before other 'bl' patterns
        elif 'blind spot' in name:
            return 'O2'
        elif 'blind' in name and 'spot' in name:
            return 'O2'
        elif re.search(r'\bBL\b|\bblind', name.lower()):  # Check for "BL" patterns like "SPY BL", "QQQ BL 5", etc. using regex
            return 'O2'
        elif 'call resistance' in name:
            return 'T1'
        elif 'put support' in name:
            return 'T1'
        elif '1d max' in name:
            return 'T1'
        elif '1d min' in name:
            return 'T1'
        elif 'hvl' in name:
            return 'T1'
        elif 'gamma wall' in name:
            return 'T1'  # Gamma wall without 0DTE is T1
        elif name.startswith('gex'):
            return 'O1'
        else:
            return 'O1'  # Default to O1 instead of O2 (no uncategorized levels)

    # Assign tiers to levels
    for level in sorted_levels:
        level['tier'] = get_tier(level)

    # Select grouping algorithm based on parameter
    if grouping_algorithm == "tradingview":
        raw_zones = grouping_algorithm_tradingview(sorted_levels, zone_threshold)
    elif grouping_algorithm == "alternative":
        raw_zones = grouping_algorithm_alternative(sorted_levels, zone_threshold)
    else:  # default algorithm
        raw_zones = grouping_algorithm_default(sorted_levels, zone_threshold)

    # Determine if we're in "specific group selection mode" (only few groups selected)
    # If there are 10 or fewer distinct groups, we consider it specific group selection
    # If all 11 tabs (groups) are selected, we use the original complex logic
    all_groups = set(level.get('group', 'uncategorized') for level in levels)
    is_specific_group_mode = len(all_groups) <= 10  # If 10 or fewer groups, use permissive logic

    # Apply minimum level requirements per tier type
    zones = []
    for zone_data in raw_zones:
        zone = zone_data['levels']
        # Count tiers in this zone
        tier_counts = {'T1': 0, 'T2': 0, 'O1': 0, 'O2': 0}
        tickers_in_zone = set()
        for level in zone:
            tier = level['tier']
            if tier in tier_counts:
                tier_counts[tier] += 1
            tickers_in_zone.add(level.get('ticker', ''))

        # Check if this is a special T1 zone
        is_special_t1_zone = zone_data.get('is_special_t1_zone', False)

        # Determine minimums based on ticker
        # NQ uses 3 as minimum, ES uses 2 as minimum
        is_nq_zone = 'NQ' in tickers_in_zone
        is_es_zone = 'ES' in tickers_in_zone

        # If mixed tickers, use the higher minimum (NQ rules)
        min_required = 2 if is_es_zone and not is_nq_zone else 3

        # Check if zone meets minimum requirements
        zone_valid = False

        # Debug logging
        logger.debug(f"DEBUG: Zone validation - min_required: {min_required}, tier_counts: {tier_counts}, is_special_t1_zone: {is_special_t1_zone}, is_specific_group_mode: {is_specific_group_mode}")

        # In specific group selection mode, be more permissive for certain level types
        if is_specific_group_mode:
            # For specific groups in isolation, allow single levels to form zones
            # Check both name and group fields to catch all relevant levels
            for level in zone:
                level_name_lower = level.get('name', '').lower()
                level_group_lower = level.get('group', '').lower()

                if '1d' in level_name_lower or '1d' in level_group_lower:
                    logger.debug(f"DEBUG: Specific group mode - 1D zone valid in isolation")
                    zone_valid = True
                    break
                elif 'call resistance' in level_name_lower or 'call resistance' in level_group_lower:
                    logger.debug(f"DEBUG: Specific group mode - Call resistance zone valid in isolation")
                    zone_valid = True
                    break
                elif 'put support' in level_name_lower or 'put support' in level_group_lower:
                    logger.debug(f"DEBUG: Specific group mode - Put support zone valid in isolation")
                    zone_valid = True
                    break
                elif 'gex' in level_name_lower or 'gex' in level_group_lower:
                    logger.debug(f"DEBUG: Specific group mode - GEX zone valid in isolation")
                    zone_valid = True
                    break
                elif 'hvl' in level_name_lower or 'hvl' in level_group_lower:
                    logger.debug(f"DEBUG: Specific group mode - HVL zone valid in isolation")
                    zone_valid = True
                    break
                elif 'gamma wall' in level_name_lower or 'gamma wall' in level_group_lower:
                    logger.debug(f"DEBUG: Specific group mode - Gamma wall zone valid in isolation")
                    zone_valid = True
                    break

        # Outside specific group mode, or if still not valid, use normal validation logic
        if not zone_valid:
            # Special T1 zones are valid if they contain exactly 1 T1 level
            if is_special_t1_zone and tier_counts['T1'] == 1 and len(zone) == 1:
                logger.debug(f"DEBUG: Special T1 zone valid - single T1 level")
                zone_valid = True
            # 1D Min/Max can be single-level zones
            elif any('1d' in level.get('name', '').lower() or '1d' in level.get('group', '').lower() or '1D' in level.get('name', '') or '1D' in level.get('group', '') for level in zone):
                logger.debug(f"DEBUG: Zone valid - contains 1D level")
                zone_valid = True
            # BL (O2) needs minimum levels unless other tiers are present
            elif tier_counts['O2'] > 0:
                logger.debug(f"DEBUG: Checking BL zone - O2 count: {tier_counts['O2']}, other tiers: {tier_counts['T1'] + tier_counts['T2'] + tier_counts['O1']}")
                # Must have minimum BL levels AND no other tiers, OR have other tiers present
                if (tier_counts['O2'] >= min_required and tier_counts['T1'] + tier_counts['T2'] + tier_counts['O1'] == 0) or \
                   (tier_counts['T1'] + tier_counts['T2'] + tier_counts['O1'] > 0):
                    logger.debug(f"DEBUG: BL zone valid")
                    zone_valid = True
                else:
                    logger.debug(f"DEBUG: BL zone NOT valid - needs {min_required} BL levels or other tiers")

            # 0DTE (T2) needs minimum levels unless other tiers are present
            elif tier_counts['T2'] > 0:
                if tier_counts['T2'] >= min_required or (tier_counts['T1'] + tier_counts['O1'] + tier_counts['O2']) > 0:
                    zone_valid = True

            # T1 needs minimum levels unless other tiers are present
            elif tier_counts['T1'] > 0:
                if tier_counts['T1'] >= min_required or (tier_counts['T2'] + tier_counts['O1'] + tier_counts['O2']) > 0:
                    zone_valid = True

            # GEX (O1) needs minimum levels unless other tiers are present
            elif tier_counts['O1'] > 0:
                if tier_counts['O1'] >= min_required or (tier_counts['T1'] + tier_counts['T2'] + tier_counts['O2']) > 0:
                    zone_valid = True

        # If zone is valid, add it to the final zones list
        if zone_valid:
            zones.append(zone_data)

    # Generate summary string
    summary_parts = []
    for i, zone_data in enumerate(zones):
        zone = zone_data['levels']
        if not zone:
            continue

        # Use stored zone boundaries for 1D zones and special T1 zones, otherwise calculate from levels
        if zone_data.get('is_one_d_zone') or zone_data.get('is_special_t1_zone'):
            zone_min = zone_data['zone_min']
            zone_max = zone_data['zone_max']
        else:
            zone_min = min(l['value'] for l in zone)
            zone_max = max(l['value'] for l in zone)

        # Count tiers in this zone
        tier_counts = {'T1': 0, 'T2': 0, 'O1': 0, 'O2': 0}
        for level in zone:
            tier = level['tier']
            if tier in tier_counts:
                tier_counts[tier] += 1

        # Find the level with the highest priority (T1 > T2 > O1 > O2)
        priority_levels = sorted(zone, key=lambda x: {
            'T1': 0, 'T2': 1, 'O1': 2, 'O2': 3
        }.get(x['tier'], 3))
        reference_level = priority_levels[0] if priority_levels else zone[0]

        summary_part = f"{zone_max:.2f},T1={tier_counts['T1']},T2={tier_counts['T2']},O1={tier_counts['O1']},O2={tier_counts['O2']},{reference_level['value']:.2f}"
        summary_parts.append(summary_part)

    summary_string = ";".join(summary_parts)

    # Generate detailed output
    detailed_lines = []
    for i, zone_data in enumerate(zones, 1):
        zone = zone_data['levels']
        if not zone:
            continue

        # Use stored zone boundaries for 1D zones and special T1 zones, otherwise calculate from levels
        if zone_data.get('is_one_d_zone') or zone_data.get('is_special_t1_zone'):
            zone_min = zone_data['zone_min']
            zone_max = zone_data['zone_max']
        else:
            zone_min = min(l['value'] for l in zone)
            zone_max = max(l['value'] for l in zone)

        # Count tiers in this zone
        tier_counts = {'T1': 0, 'T2': 0, 'O1': 0, 'O2': 0}
        for level in zone:
            tier = level['tier']
            if tier in tier_counts:
                tier_counts[tier] += 1
            # Debug logging
            logger.debug(f"DEBUG: Level {level['name']} (ticker: {level.get('ticker', 'Unknown')}) has tier: {tier}")

        # Debug logging for zone
        logger.debug(f"DEBUG: Zone {i} tier counts: {tier_counts}")
        logger.debug(f"DEBUG: Zone {i} is_special_t1_zone: {zone_data.get('is_special_t1_zone', False)}")

        # Skip zones with no valid tiers (all counts are zero)
        if sum(tier_counts.values()) == 0:
            logger.debug(f"DEBUG: Skipping zone {i} - no valid tiers")
            continue

        # Add special label for special T1 zones
        zone_label = f"Zone {i}"
        if zone_data.get('is_special_t1_zone', False):
            zone_label = f"Special T1 Zone {i}"

        detailed_line = f"{zone_label}: {zone_min:.2f} - {zone_max:.2f} (T1:{tier_counts['T1']}, T2:{tier_counts['T2']}, O1:{tier_counts['O1']}, O2:{tier_counts['O2']})"
        detailed_lines.append(detailed_line)

        # Add levels in this zone
        for level in sorted(zone, key=lambda x: x['value']):
            source = level.get('source_image', 'Unknown')
            ticker = level.get('ticker', 'Unknown')
            # Format the level name with proper capitalization
            name = level['name']
            # Special formatting for common level types
            if name.lower().startswith('bl '):
                name = name.upper()  # BL levels should be uppercase
            elif name.lower() in ['hvl', 'gamma wall', 'call resistance', 'put support']:
                name = name.title()  # Capitalize first letter of each word
            elif name.lower().startswith('gex '):
                name = name.upper()  # GEX levels should be uppercase
            # 0DTE levels are already properly formatted in grouping service

            detailed_lines.append(f"  - {ticker} {name}: {level['value']:.2f} ({source})")

        detailed_lines.append("")  # Empty line between zones

    detailed_output = "\n".join(detailed_lines).strip()

    result = {
        "total_levels": len(levels),
        "zones": zones,
        "summary_string": summary_string,
        "detailed_output": detailed_output,
        "summary": f"Analyzed {len(levels)} levels across {len(zones)} zones."
    }

    return result


def grouping_algorithm_default(sorted_levels: List[Dict[str, Any]], zone_threshold: float) -> List[Dict[str, Any]]:
    """
    Default grouping algorithm with special T1 zone logic
    """
    # Group levels into zones based on the threshold
    raw_zones = []

    # First, identify 1D Min/Max levels and create fixed-width zones for them
    one_d_levels = [level for level in sorted_levels if '1d' in level.get('name', '').lower() or '1d' in level.get('group', '').lower() or '1D' in level.get('name', '') or '1D' in level.get('group', '')]
    other_levels = [level for level in sorted_levels if '1d' not in level.get('name', '').lower() and '1d' not in level.get('group', '').lower() and '1D' not in level.get('name', '') and '1D' not in level.get('group', '')]

    # Create zones for 1D Min/Max levels
    for one_d_level in one_d_levels:
        ticker = one_d_level.get('ticker', '')
        # Fixed width: 3 points for NQ, 1 point for ES
        fixed_width = 3 if ticker == 'NQ' else 1

        zone = [one_d_level]
        one_d_value = one_d_level['value']
        # Center the zone on the 1D level
        zone_min = one_d_value - (fixed_width / 2)
        zone_max = one_d_value + (fixed_width / 2)

        # Find other levels within this fixed range
        other_levels_in_range = []
        for level in other_levels:
            if zone_min <= level['value'] <= zone_max:
                zone.append(level)
                other_levels_in_range.append(level)

        # If 2 or more other levels are in range, expand to threshold rule
        if len(other_levels_in_range) >= 2:
            # Use threshold rule: zone extends from min to max within threshold
            all_values = [one_d_value] + [lvl['value'] for lvl in other_levels_in_range]
            zone_min = min(all_values)
            # Expand to threshold distance from the minimum
            zone_max = zone_min + zone_threshold

            # Add any additional levels that fall within the expanded range
            for level in other_levels:
                if level not in other_levels_in_range and zone_min <= level['value'] <= zone_max:
                    zone.append(level)

        # Store zone boundaries for 1D levels
        zone_data = {
            'levels': zone,
            'zone_min': zone_min,
            'zone_max': zone_max,
            'is_one_d_zone': True
        }
        logger.debug(f"DEBUG: Created 1D zone - level: {one_d_value}, zone_min: {zone_min}, zone_max: {zone_max}, fixed_width: {fixed_width}")
        raw_zones.append(zone_data)

    # Remove levels that were already included in 1D zones
    used_levels = set()
    for zone_data in raw_zones:
        for level in zone_data['levels']:
            used_levels.add(id(level))

    remaining_levels = [level for level in other_levels if id(level) not in used_levels]

    # Check for special T1 single-level zones FIRST, before regular threshold-based grouping
    special_t1_zones = []
    levels_processed_in_special_zones = set()
    remaining_levels_after_special = remaining_levels.copy()

    for level in remaining_levels:
        # Check if this is a T1 level that should form its own zone
        if level['tier'] == 'T1':
            # Only process this T1 level if it hasn't already been processed
            if id(level) in levels_processed_in_special_zones:
                continue

            # Determine the appropriate range based on ticker
            ticker = level.get('ticker', '')
            special_range = 10.0 if ticker == 'NQ' else 2.0

            # Find all levels within the special range of this T1 level
            nearby_levels = []
            for other_level in remaining_levels:
                # Only consider levels that haven't been processed in other special zones
                if id(other_level) not in levels_processed_in_special_zones and abs(other_level['value'] - level['value']) <= special_range:
                    nearby_levels.append(other_level)

            # If this T1 level is alone within its range, create a special zone for it
            if len(nearby_levels) == 1:  # Only this T1 level
                # Create a zone just for this T1 level
                zone_data = {
                    'levels': nearby_levels,
                    'zone_min': level['value'] - (special_range / 2),
                    'zone_max': level['value'] + (special_range / 2),
                    'is_one_d_zone': False,
                    'is_special_t1_zone': True
                }
                special_t1_zones.append(zone_data)
                # Mark these levels as processed to avoid double processing
                for nearby_level in nearby_levels:
                    levels_processed_in_special_zones.add(id(nearby_level))
            elif len(nearby_levels) > 1:
                # If there are multiple T1 levels within each other's special ranges, process them together
                # but we need to make sure we handle each level only once
                if id(level) not in levels_processed_in_special_zones:
                    # Check if these levels should form a special zone (if they're all T1 levels and isolated from other types)
                    t1_levels_in_range = [l for l in nearby_levels if l['tier'] == 'T1']
                    non_t1_levels_in_range = [l for l in nearby_levels if l['tier'] != 'T1']

                    # If only T1 levels in range with no other tier types, or if there's only 1 T1 level with no other tiers
                    if len(t1_levels_in_range) == len(nearby_levels) or (len(t1_levels_in_range) == 1 and len(non_t1_levels_in_range) == 0):
                        # Create special zone for isolated T1 levels
                        zone_data = {
                            'levels': nearby_levels,
                            'zone_min': min(l['value'] for l in nearby_levels) - (special_range / 2),
                            'zone_max': max(l['value'] for l in nearby_levels) + (special_range / 2),
                            'is_one_d_zone': False,
                            'is_special_t1_zone': True
                        }
                        special_t1_zones.append(zone_data)
                        # Mark these levels as processed to avoid double processing
                        for nearby_level in nearby_levels:
                            levels_processed_in_special_zones.add(id(nearby_level))
                    else:
                        # These levels should continue to regular processing
                        pass
            else:
                # This should be rare, but handle if no levels found
                zone_data = {
                    'levels': [level],
                    'zone_min': level['value'] - (special_range / 2),
                    'zone_max': level['value'] + (special_range / 2),
                    'is_one_d_zone': False,
                    'is_special_t1_zone': True
                }
                special_t1_zones.append(zone_data)
                levels_processed_in_special_zones.add(id(level))

    # Now create a list of levels that were NOT processed in special zones
    levels_for_regular_grouping = [level for level in remaining_levels if id(level) not in levels_processed_in_special_zones]

    # Now group the remaining levels by proximity (threshold-based) - this is the regular grouping
    if levels_for_regular_grouping:
        # Sort by value to ensure proper grouping
        sorted_remaining = sorted(levels_for_regular_grouping, key=lambda x: x['value'])
        current_zone = [sorted_remaining[0]]
        current_min = sorted_remaining[0]['value']

        for level in sorted_remaining[1:]:
            if level['value'] - current_min <= zone_threshold:
                current_zone.append(level)
            else:
                raw_zones.append({
                    'levels': current_zone,
                    'zone_min': min(l['value'] for l in current_zone),
                    'zone_max': max(l['value'] for l in current_zone),
                    'is_one_d_zone': False
                })
                current_zone = [level]
                current_min = level['value']

        raw_zones.append({
            'levels': current_zone,
            'zone_min': min(l['value'] for l in current_zone),
            'zone_max': max(l['value'] for l in current_zone),
            'is_one_d_zone': False
        })

    # Add the special T1 zones to raw_zones
    raw_zones.extend(special_t1_zones)

    return raw_zones


def grouping_algorithm_tradingview(sorted_levels: List[Dict[str, Any]], zone_threshold: float) -> List[Dict[str, Any]]:
    """
    TradingView-specific grouping algorithm based on the new requirements
    1D Min/Max get 2-point zones regardless of threshold, but extended if other levels are within threshold
    Put/Call resistance/support with 2+ on same level get 2-point zones, extended for other levels within threshold
    GEX and blind spots follow threshold rules from base logic
    """
    logger.debug("DEBUG: Using TradingView-specific grouping algorithm")
    # Group levels into zones based on the new TradingView-specific requirements

    raw_zones = []

    # First, identify 1D Min/Max levels and create fixed-width zones for them
    one_d_levels = [level for level in sorted_levels if '1d' in level.get('name', '').lower() or '1d' in level.get('group', '').lower() or '1D' in level.get('name', '') or '1D' in level.get('group', '')]
    other_levels = [level for level in sorted_levels if '1d' not in level.get('name', '').lower() and '1d' not in level.get('group', '').lower() and '1D' not in level.get('name', '') and '1D' not in level.get('group', '')]

    # Create zones for 1D Min/Max levels with special rules
    for one_d_level in one_d_levels:
        ticker = one_d_level.get('ticker', '')
        # Fixed width: always 2 points for 1D levels (1 above, 1 below)
        fixed_width = 2.0  # Always 2 points regardless of ticker

        zone = [one_d_level]
        one_d_value = one_d_level['value']
        # Center the zone on the 1D level
        zone_min = one_d_value - (fixed_width / 2)
        zone_max = one_d_value + (fixed_width / 2)

        # Find other levels within the zone range or within threshold range
        other_levels_in_range = []
        for level in other_levels:
            # Check if level is within the fixed 2-point zone
            if zone_min <= level['value'] <= zone_max:
                zone.append(level)
                other_levels_in_range.append(level)
            # OR, check if level is within the threshold distance and close enough to extend the zone
            elif abs(level['value'] - one_d_value) <= zone_threshold and level['value'] > one_d_value:
                # If level is within threshold, extend the zone to include it
                zone.append(level)
                other_levels_in_range.append(level)
                zone_max = max(zone_max, level['value'])  # Extend zone if needed
            elif abs(level['value'] - one_d_value) <= zone_threshold and level['value'] < one_d_value:
                # If level is within threshold on the lower side, extend the zone to include it
                zone.append(level)
                other_levels_in_range.append(level)
                zone_min = min(zone_min, level['value'])  # Extend zone if needed

        # Store zone boundaries for 1D levels
        zone_data = {
            'levels': zone,
            'zone_min': zone_min,
            'zone_max': zone_max,
            'is_one_d_zone': True
        }
        logger.debug(f"DEBUG: Created 1D zone - level: {one_d_value}, zone_min: {zone_min}, zone_max: {zone_max}, fixed_width: {fixed_width}")
        raw_zones.append(zone_data)

    # Remove levels that were already included in 1D zones
    used_levels = set()
    for zone_data in raw_zones:
        for level in zone_data['levels']:
            used_levels.add(id(level))

    remaining_levels = [level for level in other_levels if id(level) not in used_levels]

    # Group put/call resistance/support, gamma walls that appear 2+ times on same level
    # First, group levels by value to find those on same level
    levels_by_value = {}
    for level in remaining_levels:
        value_key = round(level['value'], 2)  # Round to avoid floating point precision issues
        if value_key not in levels_by_value:
            levels_by_value[value_key] = []
        levels_by_value[value_key].append(level)

    special_proximity_zones = []  # For levels that appear 2+ times at same value
    remaining_after_special_proximity = []

    for value_key, levels_at_value in levels_by_value.items():
        # Check if levels at this value include put/call resistance/support or gamma walls (2 or more)
        special_levels = [level for level in levels_at_value
                         if any(keyword in level.get('name', '').lower() or keyword in level.get('group', '').lower()
                               for keyword in ['call resistance', 'put support', 'gamma wall'])]

        if len(special_levels) >= 2:
            # Create a 2-point zone (1 above, 1 below) for these special levels
            center_value = levels_at_value[0]['value']
            zone_min = center_value - 1.0
            zone_max = center_value + 1.0

            # Include all levels at this value point
            zone = levels_at_value.copy()

            # Also include any other levels within threshold range that might be close enough
            for other_level in remaining_levels:
                if id(other_level) not in [id(l) for l in zone]:  # Not already in this zone
                    # Check if this level is within threshold distance
                    if abs(other_level['value'] - center_value) <= zone_threshold:
                        zone.append(other_level)
                        # Extend zone boundaries if needed
                        zone_min = min(zone_min, other_level['value'])
                        zone_max = max(zone_max, other_level['value'])

            # Create zone data for these special proximity levels
            zone_data = {
                'levels': zone,
                'zone_min': zone_min,
                'zone_max': zone_max,
                'is_special_proximity_zone': True
            }
            special_proximity_zones.append(zone_data)

            # Mark these levels as used
            for level in zone:
                used_levels.add(id(level))
        else:
            # These levels go to regular processing
            remaining_after_special_proximity.extend(levels_at_value)

    # Process remaining levels using threshold-based grouping (excluding those already processed)
    levels_for_regular_grouping = [level for level in remaining_after_special_proximity if id(level) not in used_levels]

    # Now group the remaining levels by proximity (threshold-based) - this is the regular grouping
    if levels_for_regular_grouping:
        # Sort by value to ensure proper grouping
        sorted_remaining = sorted(levels_for_regular_grouping, key=lambda x: x['value'])
        current_zone = [sorted_remaining[0]]
        current_min = sorted_remaining[0]['value']

        for level in sorted_remaining[1:]:
            if level['value'] - current_min <= zone_threshold:
                current_zone.append(level)
            else:
                raw_zones.append({
                    'levels': current_zone,
                    'zone_min': min(l['value'] for l in current_zone),
                    'zone_max': max(l['value'] for l in current_zone),
                    'is_one_d_zone': False
                })
                current_zone = [level]
                current_min = level['value']

        raw_zones.append({
            'levels': current_zone,
            'zone_min': min(l['value'] for l in current_zone),
            'zone_max': max(l['value'] for l in current_zone),
            'is_one_d_zone': False
        })

    # Add the special proximity zones to raw_zones
    raw_zones.extend(special_proximity_zones)

    # Also check for T1 levels that should form special zones per original logic (but with TradingView rules)
    # This is for T1 levels that are isolated within their special ranges (10 points for NQ, 2 points for ES)
    special_t1_zones = []
    levels_processed_in_special_zones = set()
    remaining_for_t1_check = [level for level in levels_for_regular_grouping if id(level) not in levels_processed_in_special_zones]

    for level in remaining_for_t1_check:
        # Check if this is a T1 level that should form its own zone
        if level['tier'] == 'T1':
            # Only process this T1 level if it hasn't already been processed
            if id(level) in levels_processed_in_special_zones:
                continue

            # Determine the appropriate range based on ticker
            ticker = level.get('ticker', '')
            special_range = 10.0 if ticker == 'NQ' else 2.0

            # Find all levels within the special range of this T1 level
            nearby_levels = []
            for other_level in remaining_for_t1_check:
                # Only consider levels that haven't been processed in other special zones
                if id(other_level) not in levels_processed_in_special_zones and abs(other_level['value'] - level['value']) <= special_range:
                    nearby_levels.append(other_level)

            # If this T1 level is alone within its range, create a special zone for it
            if len(nearby_levels) == 1:  # Only this T1 level
                # Create a zone just for this T1 level
                zone_data = {
                    'levels': nearby_levels,
                    'zone_min': level['value'] - (special_range / 2),
                    'zone_max': level['value'] + (special_range / 2),
                    'is_one_d_zone': False,
                    'is_special_t1_zone': True
                }
                special_t1_zones.append(zone_data)
                # Mark these levels as processed to avoid double processing
                for nearby_level in nearby_levels:
                    levels_processed_in_special_zones.add(id(nearby_level))
            elif len(nearby_levels) > 1:
                # If there are multiple T1 levels within each other's special ranges, process them together
                # but we need to make sure we handle each level only once
                if id(level) not in levels_processed_in_special_zones:
                    # Check if these levels should form a special zone (if they're all T1 levels and isolated from other types)
                    t1_levels_in_range = [l for l in nearby_levels if l['tier'] == 'T1']
                    non_t1_levels_in_range = [l for l in nearby_levels if l['tier'] != 'T1']

                    # If only T1 levels in range with no other tier types, or if there's only 1 T1 level with no other tiers
                    if len(t1_levels_in_range) == len(nearby_levels) or (len(t1_levels_in_range) == 1 and len(non_t1_levels_in_range) == 0):
                        # Create special zone for isolated T1 levels
                        zone_data = {
                            'levels': nearby_levels,
                            'zone_min': min(l['value'] for l in nearby_levels) - (special_range / 2),
                            'zone_max': max(l['value'] for l in nearby_levels) + (special_range / 2),
                            'is_one_d_zone': False,
                            'is_special_t1_zone': True
                        }
                        special_t1_zones.append(zone_data)
                        # Mark these levels as processed to avoid double processing
                        for nearby_level in nearby_levels:
                            levels_processed_in_special_zones.add(id(nearby_level))
                    else:
                        # These levels should continue to regular processing
                        pass
            else:
                # This should be rare, but handle if no levels found
                zone_data = {
                    'levels': [level],
                    'zone_min': level['value'] - (special_range / 2),
                    'zone_max': level['value'] + (special_range / 2),
                    'is_one_d_zone': False,
                    'is_special_t1_zone': True
                }
                special_t1_zones.append(zone_data)
                levels_processed_in_special_zones.add(id(level))

    # Add special T1 zones to raw zones if they weren't already added
    levels_already_in_zones = set()
    for zone_data in raw_zones:
        for level in zone_data['levels']:
            levels_already_in_zones.add(id(level))

    for zone_data in special_t1_zones:
        # Only add if none of the levels in this zone are already in another zone
        zone_has_new_levels = any(id(level) not in levels_already_in_zones for level in zone_data['levels'])
        if zone_has_new_levels:
            raw_zones.append(zone_data)

    return raw_zones


def grouping_algorithm_alternative(sorted_levels: List[Dict[str, Any]], zone_threshold: float) -> List[Dict[str, Any]]:
    """
    Placeholder for alternative grouping algorithm
    This function can be implemented with different logic as needed
    """
    # This is a placeholder - you can implement alternative logic here
    logger.debug("DEBUG: Using alternative grouping algorithm")
    return grouping_algorithm_default(sorted_levels, zone_threshold)  # Default for now


def perform_detailed_analysis(levels: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Performs detailed statistical and comparative analysis on the levels.

    Args:
        levels: A list of level dictionaries to analyze.

    Returns:
        A dictionary containing detailed analysis results.
    """
    logger.debug(f"DEBUG:    Performing detailed analysis on {len(levels)} levels")

    # Group levels by group
    logger.debug("DEBUG:    Grouping levels by group...")
    levels_by_group = {}
    for level in levels:
        group = level.get('group', 'Default_Group')
        if group not in levels_by_group:
            levels_by_group[group] = []
        levels_by_group[group].append(level)

    logger.debug(f"DEBUG:    Found {len(levels_by_group)} groups")

    # Calculate statistics for each group
    logger.debug("DEBUG:    Calculating statistics for each group...")
    group_statistics = {}
    all_values = []

    for group, group_levels in levels_by_group.items():
        logger.debug(f"DEBUG:    Processing group {group} with {len(group_levels)} levels")
        values = [level['value'] for level in group_levels]
        all_values.extend(values)

        group_statistics[group] = {
            "count": len(group_levels),
            "mean": float(np.mean(values)) if values else 0,
            "median": float(np.median(values)) if values else 0,
            "std_dev": float(np.std(values)) if len(values) > 1 else 0,
            "min": float(np.min(values)) if values else 0,
            "max": float(np.max(values)) if values else 0,
            "range": float(np.max(values) - np.min(values)) if values else 0
        }

    # Overall statistics
    logger.debug("DEBUG:    Calculating overall statistics...")
    overall_stats = {
        "total_levels": len(levels),
        "unique_groups": len(levels_by_group),
        "overall_mean": float(np.mean(all_values)) if all_values else 0,
        "overall_median": float(np.median(all_values)) if all_values else 0,
        "overall_std_dev": float(np.std(all_values)) if len(all_values) > 1 else 0,
        "overall_min": float(np.min(all_values)) if all_values else 0,
        "overall_max": float(np.max(all_values)) if all_values else 0
    }

    # Generate insights
    logger.debug("DEBUG:    Generating insights...")
    insights = generate_insights(levels_by_group, group_statistics)

    # Identify significant levels
    logger.debug("DEBUG:    Identifying significant levels...")
    significant_levels = identify_significant_levels(levels)

    result = {
        "total_levels": len(levels),
        "levels_by_group": levels_by_group,
        "statistics": {
            "by_group": group_statistics,
            "overall": overall_stats
        },
        "significant_levels": significant_levels,
        "insights": insights,
        "summary": f"Analyzed {len(levels)} levels across {len(levels_by_group)} groups."
    }

    logger.debug(f"DEBUG:    Analysis results: {result}")
    return result

def generate_insights(levels_by_group: Dict[str, List[Dict[str, Any]]],
                     group_statistics: Dict[str, Dict[str, float]]) -> List[str]:
    """
    Generates analytical insights based on the grouped levels and their statistics.

    Args:
        levels_by_group: Dictionary mapping group names to lists of levels
        group_statistics: Dictionary of statistics for each group

    Returns:
        List of insight strings
    """
    logger.debug("DEBUG:    Generating insights...")
    insights = []

    # Insight 1: Group size comparison
    group_counts = [(group, stats["count"]) for group, stats in group_statistics.items()]
    group_counts.sort(key=lambda x: x[1], reverse=True)

    if len(group_counts) > 1:
        largest_group, largest_count = group_counts[0]
        smallest_group, smallest_count = group_counts[-1]
        if largest_count > 0 and smallest_count > 0:
            ratio = largest_count / smallest_count
            if ratio >= 2:
                insights.append(f"Group '{largest_group}' has {ratio:.1f}x more levels than '{smallest_group}'.")
                logger.debug(f"DEBUG:    Generated group size insight: {insights[-1]}")

    # Insight 2: Price range comparison
    group_ranges = [(group, stats["range"]) for group, stats in group_statistics.items()]
    group_ranges.sort(key=lambda x: x[1], reverse=True)

    if len(group_ranges) > 1:
        widest_group, widest_range = group_ranges[0]
        narrowest_group, narrowest_range = group_ranges[-1]
        if widest_range > 0 and narrowest_range > 0:
            spread_ratio = widest_range / narrowest_range
            if spread_ratio >= 2:
                insights.append(f"'{widest_group}' has {spread_ratio:.1f}x wider price range than '{narrowest_group}'.")
                logger.debug(f"DEBUG:    Generated price range insight: {insights[-1]}")

    # Insight 3: Volatility comparison
    group_volatility = [(group, stats["std_dev"] / stats["mean"] * 100 if stats["mean"] != 0 else 0)
                       for group, stats in group_statistics.items()]
    group_volatility.sort(key=lambda x: x[1], reverse=True)

    if len(group_volatility) > 1 and group_volatility[0][1] > 0:
        most_volatile_group, highest_volatility = group_volatility[0]
        least_volatile_group, lowest_volatility = group_volatility[-1]
        volatility_ratio = highest_volatility / lowest_volatility if lowest_volatility != 0 else 0
        if volatility_ratio >= 2:
            insights.append(f"'{most_volatile_group}' is {volatility_ratio:.1f}x more volatile than '{least_volatile_group}'.")
            logger.debug(f"DEBUG:    Generated volatility insight: {insights[-1]}")

    logger.debug(f"DEBUG:    Generated {len(insights)} insights")
    return insights

def identify_significant_levels(levels: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    Identifies statistically significant levels based on their deviation from group means.

    Args:
        levels: List of all levels

    Returns:
        List of significant levels
    """
    logger.debug(f"DEBUG:    Identifying significant levels from {len(levels)} levels")

    # Group levels by group
    levels_by_group = {}
    for level in levels:
        group = level.get('group', 'Default_Group')
        if group not in levels_by_group:
            levels_by_group[group] = []
        levels_by_group[group].append(level)

    significant_levels = []

    # For each group, identify outliers (levels that are more than 2 std devs from mean)
    for group, group_levels in levels_by_group.items():
        if len(group_levels) < 3:  # Need at least 3 points for meaningful statistics
            continue

        values = [level['value'] for level in group_levels]
        mean_val = np.mean(values)
        std_val = np.std(values)

        # Identify levels that are more than 2 standard deviations from the mean
        for level in group_levels:
            z_score = abs(level['value'] - mean_val) / std_val if std_val != 0 else 0
            if z_score > 2:
                level_copy = level.copy()
                level_copy['significance'] = {
                    'z_score': round(z_score, 2),
                    'reason': 'statistical_outlier'
                }
                significant_levels.append(level_copy)
                logger.debug(f"DEBUG:    Identified significant level: {level_copy}")

    logger.debug(f"DEBUG:    Found {len(significant_levels)} significant levels")
    return significant_levels

def advanced_analysis(levels: List[Dict[str, Any]], exclusions: List[int] = None) -> Dict[str, Any]:
    """
    Advanced analysis with more sophisticated techniques.

    This would include:
    1. Correlation analysis between different level groups
    2. Trend detection and prediction
    3. Machine learning-based classification
    4. Risk assessment models

    Args:
        levels: A list of level dictionaries from the database.
        exclusions: A list of level IDs to exclude from analysis.

    Returns:
        A dictionary containing advanced analysis results.
    """
    # This would be an implementation of more advanced analysis techniques
    # For now, we fall back to the standard analysis
    logger.info("INFO:     Using advanced analysis (placeholder)...")
    return analyze_levels(levels, exclusions)