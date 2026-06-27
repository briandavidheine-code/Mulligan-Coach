import sys
from skills.parse_deck import parse_decklist, get_card_metadata, CARD_METADATA
from skills.evaluate_hand import evaluate_opening_hand, build_hand_math_report
from skills.probability import calculate_hand_percentile

def display_welcome():
    """Prints a welcome header for the Mulligan Coach application."""
    print("=" * 60)
    print("               MULLIGAN COACH - MTG LIMITED (V1)")
    print("=" * 60)
    print("Welcome! This tool evaluates MTG Limited opening hands (40-card decks)")
    print("using simple heuristics for lands, colors, curve, and early plays.\n")

def display_deck(deck: list):
    """Summarizes the parsed deck structure for the user."""
    # Count unique occurrences
    counts = {}
    for card in deck:
        counts[card] = counts.get(card, 0) + 1
        
    print(f"Loaded decklist ({len(deck)} cards total):")
    
    # Separate lands and spells
    lands = []
    spells = []
    for card, qty in counts.items():
        meta = get_card_metadata(card)
        if meta["is_land"]:
            lands.append((card, qty))
        else:
            spells.append((card, qty))
            
    print("  Lands:")
    for card, qty in sorted(lands):
        print(f"    - {qty}x {card}")
    print("  Spells:")
    for card, qty in sorted(spells):
        print(f"    - {qty}x {card}")
    print()

def get_hand_from_user(deck: list) -> list:
    """
    Prompts the user to enter a 7-card opening hand.
    Supports either typing card names or entering numbers corresponding to unique cards.
    Validates the input contains exactly 7 cards.
    """
    # Create list of unique cards for selection
    unique_cards = sorted(list(set(deck)))
    
    print("Available cards in this deck:")
    for idx, card in enumerate(unique_cards, 1):
        meta = get_card_metadata(card)
        card_type = meta["card_type"]
        info_str = f"Mana Value: {meta['mana_value']}" if not meta["is_land"] else "Land"
        print(f"  [{idx}] {card} ({card_type} - {info_str})")
    print()
    
    while True:
        try:
            print("Enter your 7-card opening hand.")
            print("You can type the card names or numbers separated by commas.")
            print("Example: 1, 1, 1, 3, 5, 6, 7  OR  Forest, Forest, Forest, Llanowar Elves, Shock, Goblin Piker, Centaur Courser")
            user_input = input(">> ").strip()
            
            if not user_input:
                print("Input cannot be empty. Please try again.\n")
                continue
                
            parts = [p.strip() for p in user_input.split(",")]
            
            # Map inputs to card names
            selected_cards = []
            invalid_inputs = []
            
            for part in parts:
                if not part:
                    continue
                # Check if it is a number matching our menu
                if part.isdigit():
                    idx = int(part) - 1
                    if 0 <= idx < len(unique_cards):
                        selected_cards.append(unique_cards[idx])
                    else:
                        invalid_inputs.append(part)
                else:
                    # Treat as card name, match case-insensitively
                    matched = None
                    for card in unique_cards:
                        if card.lower() == part.lower():
                            matched = card
                            break
                    if matched:
                        selected_cards.append(matched)
                    else:
                        invalid_inputs.append(part)
            
            # Validation checks
            if invalid_inputs:
                print(f"Error: Unknown card(s) or number(s): {', '.join(invalid_inputs)}")
                print("Please select from the available cards listed above.\n")
                continue
                
            if len(selected_cards) != 7:
                print(f"Error: You selected {len(selected_cards)} cards. An opening hand must be exactly 7 cards.\n")
                continue
                
            # Verify we don't exceed card quantities in the deck
            # This prevents someone from entering 7 copies of a card they only have 3 of in the deck
            deck_counts = {}
            for card in deck:
                deck_counts[card] = deck_counts.get(card, 0) + 1
                
            hand_counts = {}
            for card in selected_cards:
                hand_counts[card] = hand_counts.get(card, 0) + 1
                
            insufficient = []
            for card, qty in hand_counts.items():
                if qty > deck_counts.get(card, 0):
                    insufficient.append(f"{card} (selected {qty}, but deck only has {deck_counts.get(card, 0)})")
                    
            if insufficient:
                print(f"Error: Your hand contains more copies of a card than are in the deck:")
                for item in insufficient:
                    print(f"  - {item}")
                print("Please enter a valid hand from the deck.\n")
                continue
                
            return selected_cards
            
        except (KeyboardInterrupt, EOFError):
            print("\nExiting Mulligan Coach. Goodbye!")
            sys.exit(0)

def main():
    display_welcome()
    
    decklist_path = "data/sample_deck.txt"
    try:
        deck = parse_decklist(decklist_path)
    except FileNotFoundError as e:
        print(f"Error: Could not load decklist. {e}")
        sys.exit(1)
        
    display_deck(deck)
    
    hand = get_hand_from_user(deck)
    
    print("\nEvaluating hand...")
    print("-" * 40)
    print("Selected hand:")
    for card in sorted(hand):
        print(f"  - {card}")
    print("-" * 40)
    
    result = evaluate_opening_hand(hand)
    
    # Calculate hand percentile directly in main.py
    hand_percentile = None
    percentile_error = None
    try:
        hand_percentile = calculate_hand_percentile(deck, hand, num_simulations=1000, seed=42)
    except Exception as e:
        percentile_error = f"Failed to calculate deck-relative percentile: {e}"
        
    # Print in required format
    print(f"\nRecommendation: {result['recommendation']}")
    print(f"\nKeep Confidence:\n{result['confidence']}")
    
    if hand_percentile is not None:
        print(f"\nDeck-relative percentile: {hand_percentile}%")
        # Determine hand quality label based on percentile
        if hand_percentile <= 25.0:
            quality = "Below average for this deck"
        elif hand_percentile <= 45.0:
            quality = "Slightly below average for this deck"
        elif hand_percentile <= 60.0:
            quality = "Around average for this deck"
        elif hand_percentile <= 75.0:
            quality = "Above average for this deck"
        else:
            quality = "Premium opener for this deck"
        print(f"Hand Quality: {quality}")
    elif percentile_error:
        print(f"\nDeck-relative percentile: {percentile_error}")
        
    report = build_hand_math_report(deck, hand)
    if report:
        print("\n" + "=" * 60)
        print("HAND MATH REPORT")
        print("=" * 60)
        print(f"Lands in hand: {report['hand_lands']}")
        print(f"Lands remaining in deck: {report['deck_lands_remaining']} (out of {report['remaining_deck_size']} cards)")
        
        print("\nLand Drop Probabilities (Natural Draws):")
        for target, chances in sorted(report["land_drop_chances"].items()):
            suffix = "rd" if target == 3 else "th"
            print(f"- Hit {target}{suffix} land by Turn {target}: Play {chances['play']}% | Draw {chances['draw']}%")
            
        # Print layered adjustments if there are any modifiers in hand
        has_layers = False
        layered = report.get("layered_chances", {})
        for target in [3, 4, 5]:
            t_chances = layered.get(target, {})
            if (t_chances.get("creatures") or t_chances.get("draw") or 
                t_chances.get("search") or t_chances.get("filtering")):
                has_layers = True
                break
                
        if has_layers:
            print("\nLayered Mana Access (Adjusted Probabilities):")
            print("Layers are shown as independent comparisons against natural draws, not as one fully stacked cumulative model.")
            for target in [3, 4, 5]:
                t_chances = layered.get(target, {})
                if (t_chances.get("creatures") or t_chances.get("draw") or 
                    t_chances.get("search") or t_chances.get("filtering")):
                    suffix = "rd" if target == 3 else "th"
                    print(f"* Turn {target} Land Drop:")
                    print(f"  - Layer 0 (Natural draws): Play {t_chances['natural']['play']}% | Draw {t_chances['natural']['draw']}%")
                    
                    if t_chances.get("creatures"):
                        c = t_chances["creatures"]
                        print(f"  - Layer 1 (With {c['card_name']}): Play {c['play']}% | Draw {c['draw']}%")
                        
                    if t_chances.get("draw"):
                        d = t_chances["draw"]
                        print(f"  - Layer 2 (With {d['card_name']}): Play {d['play']}% | Draw {d['draw']}%")
                        
                    if t_chances.get("search"):
                        s = t_chances["search"]
                        print(f"  - Layer 3 (With {s['card_name']}): Play {s['play']}% | Draw {s['draw']}%")
                        
                    if t_chances.get("filtering"):
                        f_mod = t_chances["filtering"]
                        print(f"  - Layer 4 (With {f_mod['card_name']}): Play {f_mod['play']}% | Draw {f_mod['draw']}%")
            
        print("\nGeneric Land-Count Access by Curve Turn:")
        print("These probabilities check whether you can reach enough total mana by the target turn. They ignore color requirements.")
        for spell in report["spell_castability_chances"]:
            status = "(Already castable)" if spell["already_castable"] else f"(Requires {spell['needed_lands']} more land{'s' if spell['needed_lands'] > 1 else ''})"
            print(f"- {spell['name']} (MV {spell['mana_value']}): Play {spell['chance_on_play']}% | Draw {spell['chance_on_draw']}% {status}")
            
        print("\nColor-Aware Card Access by Curve Turn:")
        for spell in report["color_aware_chances"]:
            color_suffix = f" (requires: {spell['required_color']})" if spell['required_color'] else ""
            print(f"- {spell['name']} (MV {spell['mana_value']}){color_suffix}:")
            print(f"  * Land Access: Play {spell['chance_enough_lands_by_curve_turn_on_play']}% | Draw {spell['chance_enough_lands_by_curve_turn_on_draw']}%")
            print(f"  * Color Access: Play {spell['chance_required_color_by_curve_turn_on_play']}% | Draw {spell['chance_required_color_by_curve_turn_on_draw']}%")
            print(f"  * Combined (bottleneck estimate): Play {spell['chance_color_and_land_access_by_curve_turn_on_play']}% | Draw {spell['chance_color_and_land_access_by_curve_turn_on_draw']}%")
            
        print("\nCard Access Timeline: On Curve / +1 / +2:")
        for card in report["card_access_timelines"]:
            if card["on_curve_play"] < 100.0 or card["on_curve_draw"] < 100.0:
                print(f"- {card['name']} (MV {card['mana_value']}):")
                print(f"  * On Curve (Turn {card['mana_value']}): Play {card['on_curve_play']}% | Draw {card['on_curve_draw']}%")
                print(f"  * +1 Turn (Turn {card['mana_value'] + 1}): Play {card['plus_1_play']}% | Draw {card['plus_1_draw']}%")
                print(f"  * +2 Turns (Turn {card['mana_value'] + 2}): Play {card['plus_2_play']}% | Draw {card['plus_2_draw']}%")
                
        print("\nModifier-Adjusted Card Access by Curve Turn:")
        print("Assumes Llanowar Elves survives.")
        print("Currently this section models active Llanowar Elves-style mana creatures. Other modifier types are listed separately and may be modeled in future versions.")
        for spell in report["modifier_adjusted_chances"]:
            color_suffix = f" (requires: {spell['required_color']})" if spell['required_color'] else ""
            print(f"- {spell['name']} (MV {spell['mana_value']}){color_suffix}:")
            print(f"  * Land Access: Play {spell['chance_enough_lands_by_curve_turn_on_play']}% | Draw {spell['chance_enough_lands_by_curve_turn_on_draw']}%")
            print(f"  * Color Access: Play {spell['chance_required_color_by_curve_turn_on_play']}% | Draw {spell['chance_required_color_by_curve_turn_on_draw']}%")
            print(f"  * Combined (bottleneck estimate): Play {spell['chance_color_and_land_access_by_curve_turn_on_play']}% | Draw {spell['chance_color_and_land_access_by_curve_turn_on_draw']}%")
            
        if report["mana_modifiers"]:
            print("\nMana Modifiers in Hand:")
            for mod in report["mana_modifiers"]:
                print(f"- {mod['name']} ({', '.join(mod['categories'])})")
                
    if result.get("coaching_summary"):
        print("\nCoaching Summary:")
        for msg in result["coaching_summary"]:
            print(f"- {msg}")
            
    print("\nTechnical Details - Reasons:")
    if result["reasons"]:
        for reason in result["reasons"]:
            print(f"- {reason}")
    else:
        print("- None")
        
    print("\nTechnical Details - Risks:")
    if result["risks"]:
        for risk in result["risks"]:
            print(f"- {risk}")
    else:
        print("- None")
    print("=" * 60)

if __name__ == "__main__":
    main()
