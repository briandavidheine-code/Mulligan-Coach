from skills.parse_deck import get_card_metadata

HAND_SIZE_BASELINES = {
    7: 64,
    6: 54,
    5: 42,
    4: 28,
    3: 11,
    2: 1,
    1: 1,
}

HIT_RATE_TABLE = {
    6: {"play": 34, "draw": 46},
    8: {"play": 43, "draw": 58},
    10: {"play": 52, "draw": 68},
    12: {"play": 60, "draw": 76},
    14: {"play": 68, "draw": 82},
    16: {"play": 74, "draw": 88},
    18: {"play": 80, "draw": 92},
}

NUMBER_WORDS = {
    1: "one",
    2: "two",
    3: "three",
    4: "four",
    5: "five",
    6: "six",
    7: "seven",
}

def build_card_info(hand: list) -> tuple:
    """
    Parses each card name in the hand and retrieves its metadata.
    Returns two lists: lands (list of metadata dicts) and spells (list of metadata dicts).
    """
    lands = []
    spells = []
    for card_name in hand:
        meta = get_card_metadata(card_name)
        card_info = {
            "name": card_name,
            "is_land": meta["is_land"],
            "colors": meta["colors"],
            "mana_value": meta["mana_value"],
            "card_type": meta["card_type"],
            "produces_mana": meta["produces_mana"],
            "finds_land": meta["finds_land"],
            "draws_cards": meta["draws_cards"],
            "filters_cards": meta["filters_cards"],
            "creates_treasure": meta["creates_treasure"],
            "is_combat_trick": meta["is_combat_trick"],
            "is_removal": meta["is_removal"],
            "color_requirements": meta["color_requirements"]
        }
        if meta["is_land"]:
            lands.append(card_info)
        else:
            spells.append(card_info)
    return lands, spells

def get_colors_produced(lands: list) -> set:
    """
    Extracts the set of unique colors produced by the lands in hand.
    """
    colors_produced = set()
    for land in lands:
        for c in land["colors"]:
            colors_produced.add(c)
    return colors_produced

def analyze_castability(spells: list, colors_produced: set, num_lands: int) -> tuple:
    """
    Analyzes which spells are castable based on colors produced and land count.
    
    Returns a tuple:
    (castable_spells, uncastable_spells, missing_color_spells, future_mana_spells, earliest_castable_spell_turn, expensive_spells)
    """
    castable_spells = []
    uncastable_spells = []
    expensive_spells = []
    
    for spell in spells:
        # A spell is castable if we have a matching color and enough total lands
        has_color = not spell["colors"] or any(c in colors_produced for c in spell["colors"])
        has_enough_mana = num_lands >= spell["mana_value"]
        
        is_castable = has_color and has_enough_mana
        
        if is_castable:
            castable_spells.append(spell)
        else:
            uncastable_spells.append(spell)
            
        if spell["mana_value"] >= 4:
            expensive_spells.append(spell)

    # Compute earliest castable spell turn (lowest mana value among castable spells)
    castable_mana_values = [spell["mana_value"] for spell in castable_spells]
    earliest_castable_spell_turn = min(castable_mana_values) if castable_mana_values else None

    # Categorize uncastable spells
    missing_color_spells = [s["name"] for s in uncastable_spells if s["colors"] and not any(c in colors_produced for c in s["colors"])]
    future_mana_spells = [s["name"] for s in uncastable_spells if (not s["colors"] or any(c in colors_produced for c in s["colors"])) and num_lands < s["mana_value"]]

    return (
        castable_spells,
        uncastable_spells,
        missing_color_spells,
        future_mana_spells,
        earliest_castable_spell_turn,
        expensive_spells
    )

def build_curve_profile(spells: list, colors_produced: set, num_lands: int) -> dict:
    """
    Groups castable or potentially castable spells by their mana value / turn.
    A spell is considered potentially castable if its colors match the colors produced by lands in hand.
    If there are no lands in hand, all spells are treated as potentially castable.
    """
    profile = {
        "turn_1": [],
        "turn_2": [],
        "turn_3": [],
        "turn_4_plus": []
    }
    
    for spell in spells:
        has_color = not spell["colors"] or any(c in colors_produced for c in spell["colors"])
        
        # Include if we have the color or if we have 0 lands in hand (potentially castable later)
        if has_color or num_lands == 0:
            name = spell["name"]
            mv = spell["mana_value"]
            if mv == 1:
                profile["turn_1"].append(name)
            elif mv == 2:
                profile["turn_2"].append(name)
            elif mv == 3:
                profile["turn_3"].append(name)
            else:
                profile["turn_4_plus"].append(name)
                
    return profile

def build_hand_features(hand: list) -> dict:
    """
    Extracts objective features and statistics from the opening hand.
    This groups all non-opinionated observations in one place.
    """
    lands, spells = build_card_info(hand)
    num_lands = len(lands)
    num_spells = len(spells)
    colors_produced = get_colors_produced(lands)
    
    (
        castable_spells,
        uncastable_spells,
        missing_color_spells,
        future_mana_spells,
        earliest_castable_spell_turn,
        expensive_spells
    ) = analyze_castability(spells, colors_produced, num_lands)

    curve_profile = build_curve_profile(spells, colors_produced, num_lands)

    # Calculate curve support and mana smoothing features
    all_cards = lands + spells
    curve_support_count = 0
    has_mana_acceleration = False
    has_land_access = False
    has_card_selection = False
    has_card_draw = False
    has_treasure_or_fixing = False

    castable_names = [s["name"] for s in castable_spells]
    for card in all_cards:
        is_support = False
        # Lands are always active. Spells must be in castable_spells to be considered active.
        is_active = False
        if card.get("is_land"):
            is_active = True
        else:
            is_active = card.get("name") in castable_names
            
        if is_active:
            if card.get("produces_mana"):
                has_mana_acceleration = True
                is_support = True
            if card.get("finds_land"):
                has_land_access = True
                is_support = True
            if card.get("draws_cards"):
                has_card_draw = True
                is_support = True
            if card.get("filters_cards"):
                has_card_selection = True
                is_support = True
            if card.get("creates_treasure"):
                has_treasure_or_fixing = True
                is_support = True
                
            if is_support:
                curve_support_count += 1

    # Castable cards that produce mana
    castable_mana_producers = [c for c in castable_spells if c.get("produces_mana")]
    effective_mana_sources = num_lands + len(castable_mana_producers)

    return {
        "land_count": num_lands,
        "spell_count": num_spells,
        "colors_produced": colors_produced,
        "earliest_castable_spell_turn": earliest_castable_spell_turn,
        "castable_spell_count": len(castable_spells),
        "uncastable_spell_count": len(uncastable_spells),
        "expensive_spell_count": len(expensive_spells),
        "missing_color_spell_count": len(missing_color_spells),
        "future_mana_spell_count": len(future_mana_spells),
        "curve_profile": curve_profile,
        # Curve support and mana smoothing features
        "curve_support_count": curve_support_count,
        "has_mana_acceleration": has_mana_acceleration,
        "has_land_access": has_land_access,
        "has_card_selection": has_card_selection,
        "has_card_draw": has_card_draw,
        "has_treasure_or_fixing": has_treasure_or_fixing,
        "effective_mana_sources": effective_mana_sources,
        # Save lists/dictionaries for the evaluation phase
        "castable_spells": castable_spells,
        "uncastable_spells": uncastable_spells,
        "missing_color_spells": missing_color_spells,
        "future_mana_spells": future_mana_spells,
        "expensive_spells": expensive_spells
    }

def describe_land_count(num_lands: int) -> str:
    """
    Returns a description of the land count in the opening hand.
    """
    if num_lands == 2:
        return "Functional 2-land hand, but finding additional mana is important."
    elif num_lands == 3:
        return "Strong 3-land hand, ideal for a typical Limited opener."
    elif num_lands == 4:
        return "Stable 4-land hand, providing enough lands to develop."
    elif num_lands == 5:
        return "Decent 5-land hand, ensuring you won't miss early land drops."
    return ""

def describe_missing_colors(missing_color_spells: list) -> str:
    """
    Returns a formatted string warning about missing mana colors.
    """
    if not missing_color_spells:
        return ""
    return f"Missing color: {', '.join(missing_color_spells)} require colors not currently available."

def describe_future_mana(future_mana_spells: list, effective_mana_sources: int = None) -> str:
    """
    Returns a formatted string warning about spells requiring more land drops.
    If effective_mana_sources is provided, it filters out spells that can be cast
    using our active mana sources + castable mana producers.
    """
    if not future_mana_spells:
        return ""
        
    needed_spells = []
    for spell_name in future_mana_spells:
        if effective_mana_sources is not None:
            meta = get_card_metadata(spell_name)
            if meta["mana_value"] <= effective_mana_sources:
                continue
        needed_spells.append(spell_name)
        
    if not needed_spells:
        return ""
    verb = "requires" if len(needed_spells) == 1 else "require"
    return f"Future mana needed: {', '.join(needed_spells)} {verb} additional land drops."

def describe_expensive_spells(expensive_spells: list, num_lands: int) -> str:
    """
    Returns a description of how expensive spells affect the opening hand.
    """
    if not expensive_spells:
        return ""
    
    spell_names = ", ".join([s["name"] if isinstance(s, dict) else s for s in expensive_spells])
    
    if num_lands == 2:
        return f"Too many expensive spells (mana value 4+): {spell_names}."
    elif num_lands == 3:
        return f"Multiple expensive spells (mana value 4+): {spell_names}."
    elif num_lands in [4, 5]:
        return f"Late-game plan: expensive spells ({spell_names}) can act as finishers once mana is developed."
    return ""

def pluralize(count: int, singular: str, plural: str = None) -> str:
    return singular if count == 1 else (plural or f"{singular}s")

def describe_next_hand_size(hand_size: int) -> str:
    next_size = max(1, hand_size - 1)
    return NUMBER_WORDS.get(next_size, str(next_size))

def build_baseline_comparison(hand_size: int, hand_score: int) -> dict:
    next_size = max(1, hand_size - 1)
    next_baseline = HAND_SIZE_BASELINES.get(next_size, 1)
    current_baseline = HAND_SIZE_BASELINES.get(hand_size)

    if hand_score >= next_baseline + 8:
        verdict = "better"
    elif hand_score <= next_baseline - 8:
        verdict = "worse"
    else:
        verdict = "close to"

    next_word = describe_next_hand_size(hand_size)
    if verdict == "close to":
        summary = f"This hand looks close to a random {next_word} ({next_baseline}% baseline)."
    else:
        summary = f"This hand looks {verdict} than a random {next_word} ({next_baseline}% baseline)."
    return {
        "current_hand_size": hand_size,
        "current_baseline": current_baseline,
        "next_hand_size": next_size,
        "next_baseline": next_baseline,
        "verdict": verdict,
        "summary": summary,
    }

def estimate_live_draw_hit_rate(live_draw_count: int) -> dict:
    if live_draw_count <= 0:
        return {"play": 0, "draw": 0}

    table_counts = sorted(HIT_RATE_TABLE)
    nearest = min(table_counts, key=lambda count: abs(count - live_draw_count))
    return HIT_RATE_TABLE[nearest].copy()

def describe_functionality(features: dict) -> str:
    num_lands = features["land_count"]
    castable_count = features["castable_spell_count"]
    missing_count = features["missing_color_spell_count"]
    early_turn = features["earliest_castable_spell_turn"]

    if num_lands == 0:
        return "Functionality: no mana sources, so the hand cannot play Magic yet."
    if num_lands >= 6:
        return "Functionality: mana is available, but the hand is short on action."
    if castable_count == 0:
        return "Functionality: the hand has mana but no currently castable spell."
    if early_turn in [1, 2]:
        if missing_count:
            return "Functionality: the hand has early plays, but part of the hand waits on a missing color."
        return "Functionality: the hand can start playing early and has working mana."
    if early_turn == 3:
        return "Functionality: the hand can play Magic, but its first real play is slower."
    return "Functionality: the hand is clunky and needs help before it develops cleanly."

def is_already_functional_keep(features: dict, recommendation: str = "KEEP", confidence: str = "High") -> bool:
    return (
        recommendation == "KEEP" and
        confidence == "High" and
        2 <= features["land_count"] <= 4 and
        features["castable_spell_count"] >= 2 and
        features["earliest_castable_spell_turn"] in [1, 2] and
        features["missing_color_spell_count"] == 0
    )

def describe_hit_miss_case(features: dict, recommendation: str, confidence: str = "High", play_draw: str = None) -> str:
    missing_color_count = features["missing_color_spell_count"]
    future_mana_count = features["future_mana_spell_count"]
    castable_count = features["castable_spell_count"]
    expensive_count = features["expensive_spell_count"]

    if is_already_functional_keep(features, recommendation, confidence):
        return "Hit/miss case: No specific hit is needed. The miss case is still playable because the hand has mana, early plays, and fixing."

    if features["land_count"] == 1 and play_draw == "draw":
        return "Hit case: drawing land 2 by Turn 2 makes the hand functional. Miss case: missing land 2 by Turn 2 is costly because the hand likely falls behind immediately."

    if missing_color_count:
        hit = f"Hit case: finding the missing color unlocks {missing_color_count} {pluralize(missing_color_count, 'card')}"
    elif features["land_count"] < 3 and future_mana_count:
        hit = "Hit case: finding another early mana source repairs the curve"
    elif castable_count == 0:
        hit = "Hit case: finding a cheap castable spell gives the hand an early play"
    else:
        hit = "Hit case: a meaningful repair draw improves pressure, interaction, or mana smoothing"

    if expensive_count >= 3 and future_mana_count:
        hit += ", while extra top-end is not counted as repairing the hand"
    hit += "."

    if castable_count > 1:
        miss = "Miss case: the hand can still make a play, so missing is survivable."
    elif castable_count == 1:
        miss = "Miss case: only one card is currently castable, so missing is costly."
    elif recommendation == "MULLIGAN":
        miss = "Miss case: without help, the hand mostly fails to play Magic."
    else:
        miss = "Miss case: the hand is still awkward and must draw out of trouble."

    return f"{hit} {miss}"

def evaluate_opening_hand(hand: list, deck: list = None, play_draw: str = None) -> dict:
    """
    Evaluates a 7-card opening hand using rule-based MTG Limited heuristics.
    
    Returns a dictionary with:
      - "recommendation": "KEEP", "MULLIGAN", or "BORDERLINE"
      - "confidence": "Low", "Medium", or "High"
      - "reasons": list of strings explaining why
      - "risks": list of strings explaining risks
      - "earliest_castable_spell_turn": lowest mana value of a castable spell (or None)
      - "curve_profile": dict grouping castable/potentially castable spells by turn
      - "hand_score": integer from 0 to 100 representing hand strength
      - "hand_features": dict containing objective observations
      - "hand_percentile": float representing percentile rank vs deck, or None if deck not provided
    """
    # 1. Build hand features
    features = build_hand_features(hand)
    
    num_lands = features["land_count"]
    earliest_castable_spell_turn = features["earliest_castable_spell_turn"]
    castable_spells = features["castable_spells"]
    uncastable_spells = features["uncastable_spells"]
    missing_color_spells = features["missing_color_spells"]
    future_mana_spells = features["future_mana_spells"]
    expensive_spells = features["expensive_spells"]
    curve_profile = features["curve_profile"]

    # 2. Base evaluation logic based on land count
    reasons = []
    risks = []
    
    # Defaults
    recommendation = "KEEP"
    confidence = "High"
    
    # Standard evaluation paths
    if num_lands == 0:
        recommendation = "MULLIGAN"
        confidence = "High"
        reasons.append("0-land hand is completely unplayable.")
        risks.append("You cannot play any spells without mana sources.")
        
    elif num_lands == 7:
        recommendation = "MULLIGAN"
        confidence = "High"
        reasons.append("7-land hand contains no active spells.")
        risks.append("You have no board presence or action; you will fall behind immediately.")
        
    elif num_lands == 6:
        # Close only if the 1 spell is a cheap, castable play (turn 1 or 2)
        if earliest_castable_spell_turn in [1, 2]:
            recommendation = "BORDERLINE"
            confidence = "Medium"
            reasons.append(f"Contains a castable early play: '{castable_spells[0]['name']}'.")
            risks.append("Extremely high risk of flooding (drawing too many lands) with 6 lands already.")
        else:
            recommendation = "MULLIGAN"
            confidence = "High"
            reasons.append("6-land hand offers very little action.")
            risks.append("High risk of mana flood; the single spell is either uncastable or too slow.")
            
    elif num_lands == 1:
        # One-landers are speculative. On the draw, the real test is land 2 by Turn 2.
        if earliest_castable_spell_turn in [1, 2]:
            recommendation = "BORDERLINE"
            confidence = "Medium" if play_draw == "draw" else "Low"
            reasons.append("Contains 1-mana castable spell(s) to start the game.")
            if play_draw == "draw":
                reasons.append("On the draw, this hand is judged by whether it finds land 2 by Turn 2.")
                risks.append("Missing the second land by Turn 2 is costly and can make the hand too slow.")
            else:
                risks.append("Extremely high risk of mana screw. You must draw lands immediately to play other spells.")
        else:
            recommendation = "MULLIGAN"
            confidence = "High"
            reasons.append("1-land hand with no castable early plays is too slow and risky.")
            risks.append("High risk of failing to cast any spells in the early turns.")
            
    elif num_lands == 5:
        # Treat 5-land hands as risky/close
        reasons.append(describe_land_count(5))
        
        # Check for expensive spells as a potential late-game plan in 5-land hands
        desc_expensive = describe_expensive_spells(expensive_spells, 5)
        if desc_expensive:
            reasons.append(desc_expensive)
            
        if earliest_castable_spell_turn is not None:
            recommendation = "BORDERLINE"
            confidence = "Medium"
            reasons.append("You have castable spells to interact with the board.")
            risks.append("Risk of mana flood (drawing too many lands and not enough spells).")
        else:
            recommendation = "MULLIGAN"
            confidence = "Medium"
            
            desc_missing = describe_missing_colors(missing_color_spells)
            if desc_missing:
                risks.append(desc_missing)
            desc_future = describe_future_mana(future_mana_spells, features["effective_mana_sources"])
            if desc_future:
                risks.append(desc_future)
                
            risks.append("No active play and high risk of drawing more lands (mana flood).")
            
    else:  # 2, 3, or 4 lands
        reasons.append(describe_land_count(num_lands))
        
        # Castability checks for uncastable spells
        if len(uncastable_spells) > 0:
            desc_missing = describe_missing_colors(missing_color_spells)
            if desc_missing:
                risks.append(desc_missing)
            desc_future = describe_future_mana(future_mana_spells, features["effective_mana_sources"])
            if desc_future:
                risks.append(desc_future)
        
        # Early plays check using earliest castable spell turn
        if earliest_castable_spell_turn in [1, 2]:
            strong_plays = [s["name"] for s in castable_spells if s["mana_value"] <= 2 and not s.get("is_combat_trick")]
            if strong_plays:
                reasons.append(f"Strong early play (mana value 1-2): {', '.join(strong_plays)}.")
        elif earliest_castable_spell_turn == 3:
            acceptable_plays = [s["name"] for s in castable_spells if s["mana_value"] == 3]
            reasons.append(f"Acceptable first play (mana value 3): {', '.join(acceptable_plays)}.")
        elif earliest_castable_spell_turn is not None and earliest_castable_spell_turn >= 4:
            slow_plays = [s["name"] for s in castable_spells]
            risks.append(f"Slow start risk: first castable play is mana value 4+ ({', '.join(slow_plays)}).")
            recommendation = "BORDERLINE"
            confidence = "Medium"
        else:  # earliest_castable_spell_turn is None
            risks.append("No currently castable spells in hand.")
            if recommendation != "MULLIGAN":
                recommendation = "BORDERLINE"
                confidence = "Medium"
            
        # Expensive spells check
        if len(expensive_spells) >= 3:
            desc_expensive = describe_expensive_spells(expensive_spells, num_lands)
            if desc_expensive:
                if num_lands == 2:
                    risks.append(desc_expensive)
                    recommendation = "BORDERLINE"
                    confidence = "Medium"
                elif num_lands == 3:
                    risks.append(desc_expensive)
                elif num_lands == 4:
                    reasons.append(desc_expensive)
                
        # If all spells in hand are uncastable
        if len(castable_spells) == 0:
            recommendation = "MULLIGAN"
            confidence = "High"
            reasons.append("All spells in hand are currently uncastable.")
            risks.append("Cannot affect the board until drawing correct lands.")
            
        # If perfect hand (3-4 lands, castable early plays, no color issues)
        if len(uncastable_spells) == 0 and earliest_castable_spell_turn in [1, 2] and len(expensive_spells) < 3:
            recommendation = "KEEP"
            confidence = "High"
            reasons.append("All spells in hand are castable with current mana colors.")
            
    # Missing color is a spectrum: one working play keeps the hand in the decision space.
    if len(missing_color_spells) > 0 and len(uncastable_spells) > len(castable_spells) and len(castable_spells) > 0 and num_lands in [2, 3, 4]:
        recommendation = "BORDERLINE"
        confidence = "Medium"

    hand_size = len(hand)
    coherent_plan = len(castable_spells) > 0 and earliest_castable_spell_turn in [1, 2, 3]
    clearly_broken = num_lands == 0 or len(castable_spells) == 0 or (len(missing_color_spells) >= max(2, len(castable_spells) + 2))
    if hand_size == 6 and num_lands == 2 and coherent_plan and not clearly_broken:
        recommendation = "KEEP"
        confidence = "Medium"
        reasons.append("At six cards, a coherent 2-land hand is usually better than gambling on a random five.")
    elif hand_size == 5 and coherent_plan and not clearly_broken:
        recommendation = "KEEP"
        confidence = "Medium"
        reasons.append("At five cards, almost any coherent plan is worth keeping over a random four.")
    elif hand_size <= 4 and recommendation != "MULLIGAN":
        recommendation = "KEEP"
        confidence = "Low"
        reasons.append("At four cards or lower, this is emergency territory; keep any hand that can play Magic.")
            
    # Add mana acceleration reason if we have castable mana producers in hand
    castable_mana_producers = [c["name"] for c in castable_spells if c.get("produces_mana")]
    if castable_mana_producers:
        reasons.append(f"Mana acceleration: {', '.join(castable_mana_producers)} increases this hand's effective mana sources.")
            
    # 3. Compute hand score
    hand_score = 50
    
    # Adjust based on land count
    if num_lands == 0 or num_lands == 7:
        hand_score -= 30
    elif num_lands == 1 or num_lands == 6:
        if earliest_castable_spell_turn in [1, 2]:
            hand_score -= 10
        else:
            hand_score -= 25
    elif num_lands == 5:
        if earliest_castable_spell_turn is not None:
            hand_score -= 5
        else:
            hand_score -= 20
    elif num_lands == 2:
        if earliest_castable_spell_turn is not None:
            hand_score += 5
        else:
            hand_score -= 10
    elif num_lands == 3:
        if earliest_castable_spell_turn is not None:
            hand_score += 15
        else:
            hand_score -= 5
    elif num_lands == 4:
        if earliest_castable_spell_turn is not None:
            hand_score += 10
        else:
            hand_score -= 5
 
    # Adjust based on earliest castable spell turn (for hands with lands)
    if 0 < num_lands < 7:
        if earliest_castable_spell_turn in [1, 2]:
            hand_score += 15
        elif earliest_castable_spell_turn == 3:
            hand_score += 5
        elif earliest_castable_spell_turn is not None and earliest_castable_spell_turn >= 4:
            hand_score -= 10
        else: # None
            hand_score -= 25
 
    # Penalize missing colors
    if missing_color_spells:
        hand_score -= 15
 
    # Penalize serious flood/screw risk
    if num_lands == 2 and len(expensive_spells) >= 3:
        hand_score -= 10
 
    # Clamp the score between 0 and 100
    hand_score = max(0, min(100, hand_score))
 
    # Calculate hand percentile if deck is provided
    hand_percentile = None
    if deck:
        from skills.probability import calculate_hand_percentile
        hand_percentile = calculate_hand_percentile(deck, hand)

    baseline_comparison = build_baseline_comparison(len(hand), hand_score)
    functionality_summary = describe_functionality(features)
    hit_miss_summary = describe_hit_miss_case(features, recommendation, confidence, play_draw)

    # Calculate coaching summary
    coaching_summary = build_coaching_summary(features, recommendation, hand_score)

    # Calculate hand math report if deck is provided
    hand_math_report = None
    if deck:
        hand_math_report = build_hand_math_report(deck, hand, recommendation, confidence, play_draw)

    return {
        "recommendation": recommendation,
        "confidence": confidence,
        "reasons": reasons,
        "risks": risks,
        "earliest_castable_spell_turn": earliest_castable_spell_turn,
        "curve_profile": curve_profile,
        "hand_score": hand_score,
        "hand_features": features,
        "hand_percentile": hand_percentile,
        "baseline_comparison": baseline_comparison,
        "functionality_summary": functionality_summary,
        "hit_miss_summary": hit_miss_summary,
        "coaching_summary": coaching_summary,
        "hand_math_report": hand_math_report
    }

def calculate_color_aware_access_at_turn(spell: dict, target_turn: int, hand_lands: int, deck_lands_remaining: int, remaining_deck_size: int, lands: list, deck: list, castable_names: list, use_modifiers: bool) -> dict:
    from skills.probability import hypergeometric_cumulative
    
    mv = spell["mana_value"]
    color_reqs = spell.get("color_requirements", {})
    
    has_active_elf = "Llanowar Elves" in castable_names
    modifier_lands = 1 if (use_modifiers and has_active_elf and target_turn >= 2) else 0
    
    # Land access chances
    needed_lands = max(0, mv - hand_lands - modifier_lands)
    if needed_lands <= 0:
        land_play = 1.0
        land_draw = 1.0
    else:
        land_play = hypergeometric_cumulative(needed_lands, target_turn - 1, deck_lands_remaining, remaining_deck_size)
        land_draw = hypergeometric_cumulative(needed_lands, target_turn, deck_lands_remaining, remaining_deck_size)
        
    # Color access chances
    color_probs = []
    for C, R_C in color_reqs.items():
        hand_sources = len([land for land in lands if C in land["colors"]])
        active_sources = hand_sources
        if use_modifiers and C == "G" and has_active_elf and target_turn >= 2:
            active_sources += 1
            
        needed_sources = max(0, R_C - active_sources)
        deck_sources = len([card for card in deck if get_card_metadata(card)["is_land"] and C in get_card_metadata(card)["colors"]])
        deck_sources_remaining = deck_sources - hand_sources
        
        if needed_sources == 0:
            c_play = 1.0
            c_draw = 1.0
        else:
            c_play = hypergeometric_cumulative(needed_sources, target_turn - 1, deck_sources_remaining, remaining_deck_size)
            c_draw = hypergeometric_cumulative(needed_sources, target_turn, deck_sources_remaining, remaining_deck_size)
            
        color_probs.append((c_play, c_draw))
        
    if not color_probs:
        color_play = 1.0
        color_draw = 1.0
    else:
        color_play = min(p[0] for p in color_probs)
        color_draw = min(p[1] for p in color_probs)
        
    # Combined Access (conservative approximation, not a full joint probability calculation)
    combined_play = min(land_play, color_play)
    combined_draw = min(land_draw, color_draw)
    
    return {
        "land_play": round(land_play * 100, 1),
        "land_draw": round(land_draw * 100, 1),
        "color_play": round(color_play * 100, 1),
        "color_draw": round(color_draw * 100, 1),
        "combined_play": round(combined_play * 100, 1),
        "combined_draw": round(combined_draw * 100, 1)
    }

def card_has_any_color(card: dict, colors: set) -> bool:
    return bool(colors and any(color in colors for color in card.get("colors", [])))

def card_is_cheap_castable_spell(card: dict, colors_produced: set, effective_mana_sources: int) -> bool:
    if card.get("is_land") or card.get("mana_value", 0) > 3:
        return False
    has_color = not card.get("colors") or any(color in colors_produced for color in card.get("colors", []))
    return has_color and card.get("mana_value", 0) <= max(1, effective_mana_sources + 1)

def card_is_meaningful_live_draw(card: dict, features: dict) -> tuple:
    if card.get("is_land"):
        missing_colors = set()
        for spell_name in features.get("missing_color_spells", []):
            missing_colors.update(get_card_metadata(spell_name).get("colors", []))
        if card_has_any_color(card, missing_colors):
            return True, "missing color source"
        if features["land_count"] < 3 and features.get("future_mana_spell_count", 0) > 0:
            return True, "needed mana source"
        return False, ""

    if card.get("mana_value", 0) >= 4 and not (card.get("finds_land") or card.get("draws_cards") or card.get("filters_cards") or card.get("creates_treasure") or card.get("is_removal")):
        return False, ""
    if card.get("finds_land") or card.get("creates_treasure"):
        return True, "mana fixing"
    if card.get("draws_cards") or card.get("filters_cards"):
        return True, "card draw/selection"
    if card.get("is_removal"):
        return True, "removal"
    if card_is_cheap_castable_spell(card, features["colors_produced"], features["effective_mana_sources"]):
        return True, "cheap castable spell"
    return False, ""

def card_produces_usable_second_mana(card_name: str, spell_colors_needed: set) -> bool:
    meta = get_card_metadata(card_name)
    if meta["is_land"]:
        return not spell_colors_needed or any(color in spell_colors_needed for color in meta.get("colors", []))
    if not meta.get("produces_mana") or meta.get("mana_value") > 1:
        return False
    return not meta.get("colors") or any(color in spell_colors_needed for color in meta.get("colors", []))

def build_critical_hit_report(deck: list, hand: list, features: dict, play_draw: str, remaining_deck_size: int) -> dict | None:
    if features["land_count"] != 1 or play_draw != "draw":
        return None

    from collections import Counter
    from skills.probability import hypergeometric_cumulative

    spell_colors_needed = set()
    for spell in features.get("castable_spells", []) + features.get("uncastable_spells", []):
        if spell.get("mana_value", 0) <= 3:
            spell_colors_needed.update(spell.get("colors", []))

    remaining = Counter(deck)
    for card_name in hand:
        remaining[card_name] -= 1

    live_sources = []
    for card_name, qty in remaining.items():
        if qty <= 0:
            continue
        if card_produces_usable_second_mana(card_name, spell_colors_needed):
            live_sources.extend([card_name] * qty)

    probability = round(hypergeometric_cumulative(1, 2, len(live_sources), remaining_deck_size) * 100, 1)
    return {
        "needed": "land 2",
        "turn": 2,
        "on": "draw",
        "draw_steps": 2,
        "equivalent_window": "play by Turn 3",
        "probability": probability,
        "live_source_count": len(live_sources),
        "live_sources": sorted(live_sources),
        "summary": f"needs land 2 by Turn 2 on the draw ({probability}%)",
    }

def count_live_draws(deck: list, hand: list, features: dict, recommendation: str = "KEEP", confidence: str = "High") -> dict:
    from collections import Counter

    if is_already_functional_keep(features, recommendation, confidence):
        return {
            "required": False,
            "count": 0,
            "cards": [],
            "reasons": {},
            "hit_rate_by_turn_3": {"play": 0, "draw": 0},
            "summary": "Not required - this hand is already functional.",
            "draw_quality": "High; both lands and spells generally improve the hand.",
        }

    remaining = Counter(deck)
    for card_name in hand:
        remaining[card_name] -= 1

    live_draws = []
    reasons = {}
    for card_name, qty in remaining.items():
        if qty <= 0:
            continue
        meta = get_card_metadata(card_name).copy()
        meta["name"] = card_name
        is_live, reason = card_is_meaningful_live_draw(meta, features)
        if not is_live:
            continue
        live_draws.extend([card_name] * qty)
        reasons.setdefault(reason, 0)
        reasons[reason] += qty

    hit_rate = estimate_live_draw_hit_rate(len(live_draws))
    return {
        "required": True,
        "count": len(live_draws),
        "cards": sorted(live_draws),
        "reasons": reasons,
        "hit_rate_by_turn_3": hit_rate,
        "summary": f"{len(live_draws)} meaningful repair/improvement {pluralize(len(live_draws), 'draw')} by Turn 3",
        "draw_quality": None,
    }

def build_hand_math_report(deck: list, hand: list, recommendation: str = "KEEP", confidence: str = "High", play_draw: str = None) -> dict:
    """
    Generates a detailed mathematical report of the hand relative to the deck.
    Calculates hypergeometric probabilities for land drops and castability on curve.
    Additionally calculates layered adjustments (creatures, draw, search/cycling, selection).
    """
    from skills.probability import hypergeometric_cumulative
    import math
    
    lands, spells = build_card_info(hand)
    hand_lands = len(lands)
    
    # Calculate total lands in deck
    deck_lands = len([c for c in deck if get_card_metadata(c)["is_land"]])
    deck_lands_remaining = deck_lands - hand_lands
    remaining_deck_size = len(deck) - len(hand) # e.g. 33
    
    # 1. Land drop chances for Turns 3, 4, 5 (Layer 0)
    land_drop_chances = {}
    for target in [3, 4, 5]:
        needed = target - hand_lands
        if needed <= 0:
            play_chance = 1.0
            draw_chance = 1.0
        else:
            # On the play: draws = target - 1
            play_chance = hypergeometric_cumulative(needed, target - 1, deck_lands_remaining, remaining_deck_size)
            # On the draw: draws = target
            draw_chance = hypergeometric_cumulative(needed, target, deck_lands_remaining, remaining_deck_size)
            
        land_drop_chances[target] = {
            "play": round(play_chance * 100, 1),
            "draw": round(draw_chance * 100, 1)
        }
        
    # Gather metadata of cards in hand, appending name for reference
    hand_meta = []
    for name in hand:
        meta = get_card_metadata(name).copy()
        meta["name"] = name
        hand_meta.append(meta)
        
    features = build_hand_features(hand)
    castable_names = [s["name"] for s in features["castable_spells"]]
    
    # Filter modifiers to ensure color requirements are met
    mana_creatures = [c for c in hand_meta if c["produces_mana"] and c["name"] in castable_names]
    draw_spells = [c for c in hand_meta if c["draws_cards"] > 0 and c["name"] not in features["missing_color_spells"]]
    search_spells = [c for c in hand_meta if c["finds_land"] and c["name"] not in features["missing_color_spells"]]
    filter_spells = [c for c in hand_meta if c["filters_cards"] > 0 and c["name"] not in features["missing_color_spells"]]
    
    # 2. Layered adjustments calculation for Turns 3, 4, 5
    layered_chances = {}
    for target in [3, 4, 5]:
        needed = target - hand_lands
        layered_chances[target] = {
            "natural": land_drop_chances[target],
            "creatures": None,
            "draw": None,
            "search": None,
            "filtering": None
        }
        
        # Layer 1: Mana Creatures
        # Mana creatures castable by target - 1
        active_creatures = [c for c in mana_creatures if c["mana_value"] <= target - 1]
        if active_creatures:
            c_count = len(active_creatures)
            needed_with_c = max(0, needed - c_count)
            if needed_with_c <= 0:
                l1_play = 1.0
                l1_draw = 1.0
            else:
                l1_play = hypergeometric_cumulative(needed_with_c, target - 1, deck_lands_remaining, remaining_deck_size)
                l1_draw = hypergeometric_cumulative(needed_with_c, target, deck_lands_remaining, remaining_deck_size)
            layered_chances[target]["creatures"] = {
                "play": round(l1_play * 100, 1),
                "draw": round(l1_draw * 100, 1),
                "card_name": active_creatures[0]["name"]
            }
            
        # Layer 2: Draw Spells
        # Draw spells castable by target - 1
        active_draws = [c for c in draw_spells if c["mana_value"] <= target - 1]
        if active_draws:
            best_draw = max(active_draws, key=lambda c: c["draws_cards"])
            M = best_draw["mana_value"]
            D = best_draw["draws_cards"]
            
            # Play: P_cast is based on target - 2 draws
            draws_cast_play = target - 2
            p_cast_play = hypergeometric_cumulative(M - hand_lands, draws_cast_play, deck_lands_remaining, remaining_deck_size) if M > hand_lands else 1.0
            p_with_draw_play = hypergeometric_cumulative(needed, (target - 1) + D - 1, deck_lands_remaining, remaining_deck_size)
            p_natural_play = land_drop_chances[target]["play"] / 100.0
            l2_play = p_cast_play * p_with_draw_play + (1.0 - p_cast_play) * p_natural_play
            
            # Draw: P_cast is based on target - 1 draws
            draws_cast_draw = target - 1
            p_cast_draw = hypergeometric_cumulative(M - hand_lands, draws_cast_draw, deck_lands_remaining, remaining_deck_size) if M > hand_lands else 1.0
            p_with_draw_draw = hypergeometric_cumulative(needed, target + D - 1, deck_lands_remaining, remaining_deck_size)
            p_natural_draw = land_drop_chances[target]["draw"] / 100.0
            l2_draw = p_cast_draw * p_with_draw_draw + (1.0 - p_cast_draw) * p_natural_draw
            
            layered_chances[target]["draw"] = {
                "play": round(l2_play * 100, 1),
                "draw": round(l2_draw * 100, 1),
                "card_name": best_draw["name"]
            }
            
        # Layer 3: Land Search / Cycling
        active_searches = []
        for c in search_spells:
            cost = c["landcycling_cost"] if c["landcycling_cost"] > 0 else c["mana_value"]
            if cost <= target - 1:
                active_searches.append((cost, c))
        if active_searches:
            best_cost, best_search = min(active_searches, key=lambda x: x[0])
            C = best_cost
            
            # Play
            draws_cycle_play = target - 2
            p_cycle_play = hypergeometric_cumulative(C - hand_lands, draws_cycle_play, deck_lands_remaining, remaining_deck_size) if C > hand_lands else 1.0
            p_with_cycle_play = hypergeometric_cumulative(needed - 1, target - 1, deck_lands_remaining, remaining_deck_size)
            p_natural_play = land_drop_chances[target]["play"] / 100.0
            l3_play = p_cycle_play * p_with_cycle_play + (1.0 - p_cycle_play) * p_natural_play
            
            # Draw
            draws_cycle_draw = target - 1
            p_cycle_draw = hypergeometric_cumulative(C - hand_lands, draws_cycle_draw, deck_lands_remaining, remaining_deck_size) if C > hand_lands else 1.0
            p_with_cycle_draw = hypergeometric_cumulative(needed - 1, target, deck_lands_remaining, remaining_deck_size)
            p_natural_draw = land_drop_chances[target]["draw"] / 100.0
            l3_draw = p_cycle_draw * p_with_cycle_draw + (1.0 - p_cycle_draw) * p_natural_draw
            
            layered_chances[target]["search"] = {
                "play": round(l3_play * 100, 1),
                "draw": round(l3_draw * 100, 1),
                "card_name": best_search["name"]
            }
            
        # Layer 4: Filtering / Card Selection
        active_filters = [c for c in filter_spells if c["mana_value"] <= target - 1]
        if active_filters:
            best_filter = max(active_filters, key=lambda c: c["filters_cards"])
            M = best_filter["mana_value"]
            S = best_filter["filters_cards"]
            extra_draws = S * 0.4
            
            def interpolate_hypergeometric(needed_cards, float_draws):
                n_floor = int(math.floor(float_draws))
                n_ceil = int(math.ceil(float_draws))
                frac = float_draws - n_floor
                p_floor = hypergeometric_cumulative(needed_cards, n_floor, deck_lands_remaining, remaining_deck_size)
                p_ceil = hypergeometric_cumulative(needed_cards, n_ceil, deck_lands_remaining, remaining_deck_size)
                return (1.0 - frac) * p_floor + frac * p_ceil
                
            # Play
            draws_cast_play = target - 2
            p_cast_play = hypergeometric_cumulative(M - hand_lands, draws_cast_play, deck_lands_remaining, remaining_deck_size) if M > hand_lands else 1.0
            p_with_filter_play = interpolate_hypergeometric(needed, (target - 1) + extra_draws)
            p_natural_play = land_drop_chances[target]["play"] / 100.0
            l4_play = p_cast_play * p_with_filter_play + (1.0 - p_cast_play) * p_natural_play
            
            # Draw
            draws_cast_draw = target - 1
            p_cast_draw = hypergeometric_cumulative(M - hand_lands, draws_cast_draw, deck_lands_remaining, remaining_deck_size) if M > hand_lands else 1.0
            p_with_filter_draw = interpolate_hypergeometric(needed, target + extra_draws)
            p_natural_draw = land_drop_chances[target]["draw"] / 100.0
            l4_draw = p_cast_draw * p_with_filter_draw + (1.0 - p_cast_draw) * p_natural_draw
            
            layered_chances[target]["filtering"] = {
                "play": round(l4_play * 100, 1),
                "draw": round(l4_draw * 100, 1),
                "card_name": best_filter["name"]
            }
        
    # 3. Spell castability chances on curve
    spell_castability_chances = []
    
    for spell in spells:
        name = spell["name"]
        mv = spell["mana_value"]
        already_castable = name in castable_names
        
        needed = mv - hand_lands
        if already_castable or needed <= 0:
            play_chance = 1.0
            draw_chance = 1.0
        else:
            play_chance = hypergeometric_cumulative(needed, mv - 1, deck_lands_remaining, remaining_deck_size)
            draw_chance = hypergeometric_cumulative(needed, mv, deck_lands_remaining, remaining_deck_size)
            
        spell_castability_chances.append({
            "name": name,
            "mana_value": mv,
            "chance_on_play": round(play_chance * 100, 1),
            "chance_on_draw": round(draw_chance * 100, 1),
            "already_castable": already_castable,
            "needed_lands": max(0, needed)
        })
        
    # 4. Mana modifiers in hand
    mana_modifiers = []
    for c in hand_meta:
        is_mod = (
            c["produces_mana"] or
            c["finds_land"] or
            c["draws_cards"] > 0 or
            c["filters_cards"] > 0 or
            c["creates_treasure"]
        )
        if is_mod:
            categories = []
            if c["produces_mana"]: categories.append("Mana Creature")
            if c["finds_land"]: categories.append("Land search" if c["landcycling_cost"] == 0 else "Landcycling")
            if c["draws_cards"] > 0: categories.append("Card draw")
            if c["filters_cards"] > 0: categories.append("Card selection")
            if c["creates_treasure"]: categories.append("Treasure/fixing")
            
            # Determine active / inactive status
            if c["is_land"]:
                status = "active"
            else:
                if c["name"] in castable_names:
                    status = "active"
                elif c["name"] in features["missing_color_spells"]:
                    status = "inactive: missing required color"
                else:
                    status = "inactive"
            categories.append(status)
            
            mana_modifiers.append({
                "name": c["name"],
                "categories": categories
            })
            
    # 5. Color-Aware Card Access by Curve Turn
    color_aware_chances = []
    card_access_timelines = []
    modifier_adjusted_chances = []
    for spell in spells:
        name = spell["name"]
        mv = spell["mana_value"]
        color_reqs = spell.get("color_requirements", {})
        
        # Format requirements string (e.g. GG or R)
        req_str = "".join(color * count for color, count in color_reqs.items())
        
        t0 = calculate_color_aware_access_at_turn(spell, mv, hand_lands, deck_lands_remaining, remaining_deck_size, lands, deck, castable_names, use_modifiers=False)
        t1 = calculate_color_aware_access_at_turn(spell, mv + 1, hand_lands, deck_lands_remaining, remaining_deck_size, lands, deck, castable_names, use_modifiers=False)
        t2 = calculate_color_aware_access_at_turn(spell, mv + 2, hand_lands, deck_lands_remaining, remaining_deck_size, lands, deck, castable_names, use_modifiers=False)
        
        color_aware_chances.append({
            "name": name,
            "mana_value": mv,
            "required_color": req_str,
            "chance_enough_lands_by_curve_turn_on_play": t0["land_play"],
            "chance_enough_lands_by_curve_turn_on_draw": t0["land_draw"],
            "chance_required_color_by_curve_turn_on_play": t0["color_play"],
            "chance_required_color_by_curve_turn_on_draw": t0["color_draw"],
            "chance_color_and_land_access_by_curve_turn_on_play": t0["combined_play"],
            "chance_color_and_land_access_by_curve_turn_on_draw": t0["combined_draw"]
        })
        
        card_access_timelines.append({
            "name": name,
            "mana_value": mv,
            "required_color": req_str,
            "on_curve_play": t0["combined_play"],
            "on_curve_draw": t0["combined_draw"],
            "plus_1_play": t1["combined_play"],
            "plus_1_draw": t1["combined_draw"],
            "plus_2_play": t2["combined_play"],
            "plus_2_draw": t2["combined_draw"]
        })
        
        # Modifier adjusted access
        m0 = calculate_color_aware_access_at_turn(spell, mv, hand_lands, deck_lands_remaining, remaining_deck_size, lands, deck, castable_names, use_modifiers=True)
        modifier_adjusted_chances.append({
            "name": name,
            "mana_value": mv,
            "required_color": req_str,
            "chance_enough_lands_by_curve_turn_on_play": m0["land_play"],
            "chance_enough_lands_by_curve_turn_on_draw": m0["land_draw"],
            "chance_required_color_by_curve_turn_on_play": m0["color_play"],
            "chance_required_color_by_curve_turn_on_draw": m0["color_draw"],
            "chance_color_and_land_access_by_curve_turn_on_play": m0["combined_play"],
            "chance_color_and_land_access_by_curve_turn_on_draw": m0["combined_draw"]
        })
            
    live_draw_report = count_live_draws(deck, hand, features, recommendation, confidence)
    critical_hit_report = build_critical_hit_report(deck, hand, features, play_draw, remaining_deck_size)

    return {
        "hand_lands": hand_lands,
        "deck_lands_remaining": deck_lands_remaining,
        "remaining_deck_size": remaining_deck_size,
        "land_drop_chances": land_drop_chances,
        "spell_castability_chances": spell_castability_chances,
        "castable_spells": castable_names,
        "future_mana_spells": features["future_mana_spells"],
        "mana_modifiers": mana_modifiers,
        "layered_chances": layered_chances,
        "color_aware_chances": color_aware_chances,
        "card_access_timelines": card_access_timelines,
        "modifier_adjusted_chances": modifier_adjusted_chances,
        "live_draws": live_draw_report,
        "critical_hit": critical_hit_report
    }

def build_coaching_summary(features: dict, recommendation: str, hand_score: int) -> list:
    """
    Analyzes hand features and generates strategic coaching insight messages.
    """
    messages = []
    
    num_lands = features["land_count"]
    has_mana_accel = features["has_mana_acceleration"]
    castable_spells = features["castable_spells"]
    expensive_spells = features["expensive_spells"]
    
    # Check for color risk first to prioritize it
    missing_color_spells = features.get("missing_color_spells", [])
    uncastable_spells = features.get("uncastable_spells", [])
    if len(missing_color_spells) > 0 and len(uncastable_spells) > len(castable_spells):
        messages.append("This hand is highly risky due to missing colors; most of your spells cannot be cast.")
    
    # Check for stranded Llanowar Elves
    all_spells = features.get("castable_spells", []) + features.get("uncastable_spells", [])
    has_elves_in_hand = any(s["name"] == "Llanowar Elves" for s in all_spells)
    is_elves_castable = any(s["name"] == "Llanowar Elves" for s in features.get("castable_spells", []))
    if has_elves_in_hand and not is_elves_castable:
        if "G" not in features.get("colors_produced", set()):
            messages.append("Llanowar Elves would normally improve this hand, but it is currently stranded without a green source.")
    
    # Check for specific cards by name in castable spells
    has_elves = any(s["name"] == "Llanowar Elves" for s in castable_spells)
    has_piker = any(s["name"] == "Goblin Piker" for s in castable_spells)
    has_courser = any(s["name"] == "Centaur Courser" for s in castable_spells)
    
    # 1. Premium 2-land hand with Llanowar Elves (Sample Hand case)
    if num_lands == 2 and has_elves and recommendation == "KEEP":
        messages.append("This is a keep because Llanowar Elves turns a risky 2-land hand into a functional curve.")
        if has_piker or has_courser:
            messages.append("Your likely plan is T1 Llanowar Elves into a 2- or 3-mana play.")
        messages.append("The main risk is that if Llanowar Elves is removed, the hand becomes much more dependent on drawing lands.")
        
        # Payoffs warning
        if expensive_spells:
            messages.append("The expensive cards are not part of the opening plan; they are payoff if you continue hitting mana.")
            
    # 2. General 0 or 7 land hands
    elif num_lands == 0 or num_lands == 7:
        messages.append("This hand is unplayable due to lack of action or lack of mana. Easy mulligan.")
        
    # 3. General 6 land hands
    elif num_lands == 6:
        messages.append("This hand suffers from extreme flood risk. You will have too few active spells to compete.")
        
    # 4. General 1 land hands
    elif num_lands == 1:
        if has_mana_accel:
            messages.append("A 1-land hand is extremely fragile. Even with a mana creature, you must draw land drops immediately.")
        else:
            messages.append("This hand cannot develop. A 1-land hand without extremely cheap proactive plays is an automatic mulligan.")
            
    # 5. General 5 land hands
    elif num_lands == 5:
        messages.append("With 5 lands, you risk running out of gas quickly. Focus on playing your threats and hope to draw action instead of more mana.")
        
    # 6. General 2 land hands without acceleration
    elif num_lands == 2:
        if has_mana_accel:
            messages.append("This 2-land hand is more keepable because Llanowar Elves acts as a bridge to 3 mana.")
            messages.append("The hand depends heavily on Llanowar Elves surviving; if it dies, the hand becomes much slower.")
        else:
            has_2_drop = any(s["mana_value"] == 2 for s in castable_spells)
            base_msg = "This 2-land hand requires you to draw your third land on time to function."
            if has_2_drop:
                messages.append(f"{base_msg} Look to play your 2-drop to buy time.")
            else:
                messages.append(f"{base_msg} Your only immediate play is cheap interaction, so the hand still needs help.")
            
    # 7. Standard 3 or 4 land hands
    else:
        messages.append("This hand has a solid foundation of lands and spells to start the game.")
        
        # Check tempo
        earliest_turn = features["earliest_castable_spell_turn"]
        if earliest_turn is not None and earliest_turn >= 4:
            messages.append("Your realistic early plan is to develop mana first, then deploy your 3-drop.")
        elif earliest_turn is not None:
            messages.append("Your early plan is to deploy your cheap spells on curve to establish board presence.")
            
        if expensive_spells:
            messages.append("The expensive cards are not part of the opening plan; they are payoff if you continue hitting mana.")
            
    return messages
