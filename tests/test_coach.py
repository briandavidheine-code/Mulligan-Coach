import unittest
import os
import io
from contextlib import redirect_stdout
from skills.parse_deck import parse_decklist, get_card_metadata
from skills.evaluate_hand import evaluate_opening_hand

class TestMulliganCoach(unittest.TestCase):
    
    def setUp(self):
        # Create a temporary test deck list if needed, or use the existing one
        self.sample_deck_path = "data/sample_deck.txt"
        
    def test_parse_decklist(self):
        """Verifies that the deck parser correctly extracts card counts and names."""
        deck = parse_decklist(self.sample_deck_path)
        self.assertEqual(len(deck), 40)
        self.assertEqual(deck.count("Forest"), 9)
        self.assertEqual(deck.count("Mountain"), 8)
        self.assertEqual(deck.count("Llanowar Elves"), 4)
        self.assertEqual(deck.count("Colossal Dreadmaw"), 3)
        
    def test_card_metadata(self):
        """Tests metadata lookups and normalization."""
        forest_meta = get_card_metadata("forest") # lower case test
        self.assertTrue(forest_meta["is_land"])
        self.assertEqual(forest_meta["colors"], ["G"])
        
        elves_meta = get_card_metadata("Llanowar Elves")
        self.assertFalse(elves_meta["is_land"])
        self.assertEqual(elves_meta["mana_value"], 1)
        self.assertEqual(elves_meta["colors"], ["G"])
        
        unknown_meta = get_card_metadata("Nonexistent Card")
        self.assertEqual(unknown_meta["card_type"], "Unknown")
        
    def test_evaluate_hand_zero_lands(self):
        """A hand with 0 lands should always be evaluated as MULLIGAN with High confidence."""
        hand = ["Llanowar Elves", "Goblin Piker", "Shock", "Centaur Courser", "Giant Growth", "Volcanic Dragon", "Colossal Dreadmaw"]
        result = evaluate_opening_hand(hand)
        self.assertEqual(result["recommendation"], "MULLIGAN")
        self.assertEqual(result["confidence"], "High")
        self.assertTrue(any("0-land" in r for r in result["reasons"]))
        
    def test_evaluate_hand_seven_lands(self):
        """A hand with 7 lands should always be evaluated as MULLIGAN with High confidence."""
        hand = ["Forest", "Forest", "Forest", "Mountain", "Mountain", "Mountain", "Forest"]
        result = evaluate_opening_hand(hand)
        self.assertEqual(result["recommendation"], "MULLIGAN")
        self.assertEqual(result["confidence"], "High")
        self.assertTrue(any("7-land" in r for r in result["reasons"]))
        
    def test_evaluate_hand_one_land(self):
        """A hand with 1 land and no castable plays is MULLIGAN. If has 1-mana play, is BORDERLINE."""
        # Case A: Forest + Llanowar Elves (castable early play)
        hand = ["Forest", "Llanowar Elves", "Goblin Piker", "Centaur Courser", "Volcanic Dragon", "Colossal Dreadmaw", "Shock"]
        result = evaluate_opening_hand(hand)
        self.assertEqual(result["recommendation"], "BORDERLINE")
        self.assertEqual(result["confidence"], "Low")
        
        # Case B: Mountain + only Green cards or expensive cards
        hand = ["Mountain", "Llanowar Elves", "Centaur Courser", "Volcanic Dragon", "Colossal Dreadmaw", "Giant Growth", "Centaur Courser"]
        result = evaluate_opening_hand(hand)
        self.assertEqual(result["recommendation"], "MULLIGAN")
        self.assertEqual(result["confidence"], "High")
        
    def test_evaluate_hand_five_lands(self):
        """A hand with 5 lands should be BORDERLINE if we have castable plays, otherwise MULLIGAN (not auto-mulligan)."""
        # Case A: 5 lands, 2 spells (Llanowar Elves, Giant Growth - castable)
        hand = ["Forest", "Forest", "Mountain", "Mountain", "Forest", "Llanowar Elves", "Giant Growth"]
        result = evaluate_opening_hand(hand)
        self.assertEqual(result["recommendation"], "BORDERLINE")
        self.assertEqual(result["confidence"], "Medium")
        
        # Case B: 5 lands, 2 spells (Volcanic Dragon, Colossal Dreadmaw - both uncastable with 5 lands)
        hand = ["Forest", "Forest", "Mountain", "Mountain", "Forest", "Volcanic Dragon", "Colossal Dreadmaw"]
        result = evaluate_opening_hand(hand)
        self.assertEqual(result["recommendation"], "MULLIGAN")
        self.assertEqual(result["confidence"], "Medium")

    def test_evaluate_hand_six_lands(self):
        """A 6-land hand with an early play is BORDERLINE, otherwise MULLIGAN."""
        # Shock is castable with a Mountain
        hand = ["Forest", "Forest", "Forest", "Mountain", "Mountain", "Mountain", "Shock"]
        result = evaluate_opening_hand(hand)
        self.assertEqual(result["recommendation"], "BORDERLINE")
        self.assertEqual(result["confidence"], "Medium")

        # Volcanic Dragon (6 mana) is uncastable with 6 lands (requires RR, which we have, but needs 6 lands, which is fine, but it's not early play)
        # Actually Volcanic Dragon has mana value 6. Let's see: early play check requires <= 2.
        hand = ["Forest", "Forest", "Forest", "Mountain", "Mountain", "Mountain", "Volcanic Dragon"]
        result = evaluate_opening_hand(hand)
        self.assertEqual(result["recommendation"], "MULLIGAN")
        self.assertEqual(result["confidence"], "High")
        
    def test_evaluate_hand_ideal_keep(self):
        """A standard 3-land, balanced hand should be a KEEP with High confidence."""
        hand = ["Forest", "Mountain", "Forest", "Llanowar Elves", "Goblin Piker", "Shock", "Centaur Courser"]
        result = evaluate_opening_hand(hand)
        self.assertEqual(result["recommendation"], "KEEP")
        self.assertEqual(result["confidence"], "High")
        self.assertTrue(any("Strong 3-land hand" in r for r in result["reasons"]))
        
    def test_evaluate_hand_color_screw(self):
        """A 3-land hand with all Green lands and only Red spells should warn about colors and not be KEEP."""
        hand = ["Forest", "Forest", "Forest", "Shock", "Goblin Piker", "Volcanic Dragon", "Shock"]
        result = evaluate_opening_hand(hand)
        self.assertEqual(result["recommendation"], "MULLIGAN")
        self.assertEqual(result["confidence"], "High")
        self.assertTrue(any("Color mismatch" in r or "All spells" in r for r in result["risks"] + result["reasons"]))

    def test_hand_score(self):
        """Verifies that clear mulligans get low scores, solid keeps get high scores, and borderline hands are in the middle."""
        # 1. Clear mulligan (0 lands)
        hand_0_land = ["Llanowar Elves", "Goblin Piker", "Shock", "Centaur Courser", "Giant Growth", "Volcanic Dragon", "Colossal Dreadmaw"]
        score_0_land = evaluate_opening_hand(hand_0_land)["hand_score"]
        self.assertLessEqual(score_0_land, 30)

        # 2. Solid keep (3 lands with castable early play)
        hand_solid_keep = ["Forest", "Mountain", "Forest", "Llanowar Elves", "Goblin Piker", "Shock", "Centaur Courser"]
        score_solid_keep = evaluate_opening_hand(hand_solid_keep)["hand_score"]
        self.assertGreaterEqual(score_solid_keep, 70)

        # 3. Borderline hand (5 lands with castable plays)
        hand_borderline = ["Forest", "Forest", "Mountain", "Mountain", "Forest", "Llanowar Elves", "Giant Growth"]
        score_borderline = evaluate_opening_hand(hand_borderline)["hand_score"]
        self.assertTrue(35 <= score_borderline <= 65)

    def test_calculate_hand_percentile_range(self):
        """Verifies that calculate_hand_percentile returns a float within [0.0, 100.0]."""
        from skills.probability import calculate_hand_percentile
        deck = parse_decklist(self.sample_deck_path)
        hand = ["Forest", "Mountain", "Forest", "Llanowar Elves", "Goblin Piker", "Shock", "Centaur Courser"]
        percentile = calculate_hand_percentile(deck, hand, num_simulations=100, seed=42)
        self.assertIsInstance(percentile, float)
        self.assertTrue(0.0 <= percentile <= 100.0)

    def test_calculate_hand_percentile_comparison(self):
        """Verify that premium hands get higher percentile scores than unplayable 0-land hands."""
        from skills.probability import calculate_hand_percentile
        deck = parse_decklist(self.sample_deck_path)
        
        good_hand = ["Forest", "Mountain", "Forest", "Llanowar Elves", "Goblin Piker", "Shock", "Centaur Courser"]
        bad_hand = ["Llanowar Elves", "Goblin Piker", "Shock", "Centaur Courser", "Giant Growth", "Volcanic Dragon", "Colossal Dreadmaw"]
        
        good_percentile = calculate_hand_percentile(deck, good_hand, num_simulations=100, seed=42)
        bad_percentile = calculate_hand_percentile(deck, bad_hand, num_simulations=100, seed=42)
        
        self.assertGreater(good_percentile, bad_percentile)

    def test_evaluate_hand_with_deck_parameter(self):
        """Check that evaluate_opening_hand handles optional deck and sets hand_percentile accordingly."""
        deck = parse_decklist(self.sample_deck_path)
        hand = ["Forest", "Mountain", "Forest", "Llanowar Elves", "Goblin Piker", "Shock", "Centaur Courser"]
        
        # Test without deck parameter
        res_no_deck = evaluate_opening_hand(hand)
        self.assertIn("hand_percentile", res_no_deck)
        self.assertIsNone(res_no_deck["hand_percentile"])
        
        # Test with deck parameter
        res_with_deck = evaluate_opening_hand(hand, deck)
        self.assertIsNotNone(res_with_deck["hand_percentile"])
        self.assertTrue(0.0 <= res_with_deck["hand_percentile"] <= 100.0)

    def test_curve_support_features(self):
        """Verifies that curve support features are correctly calculated and that combat tricks are excluded from early plays."""
        hand = ["Forest", "Forest", "Mountain", "Llanowar Elves", "Centaur Courser", "Giant Growth", "Shock"]
        result = evaluate_opening_hand(hand)
        features = result["hand_features"]
        
        # Lands = 3 (Forest, Forest, Mountain)
        # Llanowar Elves is castable and has produces_mana = True
        self.assertEqual(features["land_count"], 3)
        self.assertEqual(features["effective_mana_sources"], 4) # 3 lands + 1 castable Llanowar Elves
        self.assertTrue(features["has_mana_acceleration"])
        self.assertFalse(features["has_land_access"])
        self.assertEqual(features["curve_support_count"], 1) # Llanowar Elves is the only support card
        
        # Verify mana acceleration reason is present
        self.assertTrue(any("Mana acceleration: Llanowar Elves" in r for r in result["reasons"]))

        # Test that Giant Growth (combat trick) is not listed in reasons as an early play
        # Let's check a hand where Giant Growth is the only early spell
        hand_with_trick = ["Forest", "Giant Growth", "Colossal Dreadmaw", "Colossal Dreadmaw", "Volcanic Dragon", "Volcanic Dragon", "Centaur Courser"]
        result_trick = evaluate_opening_hand(hand_with_trick)
        reasons_str = " ".join(result_trick["reasons"])
        self.assertNotIn("Giant Growth", reasons_str)

        # Test effective_mana_sources filtering for future mana needed
        # With Forest + Mountain + Llanowar Elves (2 lands + Llanowar Elves), effective_mana_sources = 3.
        # Centaur Courser (3 mana) should NOT be listed as future mana needed.
        # Colossal Dreadmaw (6 mana) should still be listed.
        hand_smoothing = ["Forest", "Mountain", "Llanowar Elves", "Centaur Courser", "Colossal Dreadmaw", "Colossal Dreadmaw", "Colossal Dreadmaw"]
        result_smoothing = evaluate_opening_hand(hand_smoothing)
        risks_str = " ".join(result_smoothing["risks"])
        self.assertNotIn("Centaur Courser", risks_str)
        self.assertIn("Colossal Dreadmaw", risks_str)
        
        # Test grammatical verb agreement for a single spell ("requires")
        hand_single_future = ["Forest", "Mountain", "Llanowar Elves", "Centaur Courser", "Goblin Piker", "Shock", "Colossal Dreadmaw"]
        result_single = evaluate_opening_hand(hand_single_future)
        self.assertTrue(any("Colossal Dreadmaw requires" in r for r in result_single["risks"]))
        
        # Test grammatical verb agreement for multiple spells ("require")
        hand_multi_future = ["Forest", "Mountain", "Llanowar Elves", "Centaur Courser", "Goblin Piker", "Volcanic Dragon", "Colossal Dreadmaw"]
        result_multi = evaluate_opening_hand(hand_multi_future)
        self.assertTrue(any("Volcanic Dragon, Colossal Dreadmaw require" in r or "Colossal Dreadmaw, Volcanic Dragon require" in r for r in result_multi["risks"]))

        # Test coaching summary for the Llanowar Elves sample hand
        sample_hand = ["Forest", "Mountain", "Llanowar Elves", "Goblin Piker", "Giant Growth", "Centaur Courser", "Colossal Dreadmaw"]
        result_sample = evaluate_opening_hand(sample_hand)
        coaching = result_sample.get("coaching_summary", [])
        self.assertTrue(any("Llanowar Elves turns a risky 2-land hand" in msg for msg in coaching))
        self.assertTrue(any("Llanowar Elves into a 2- or 3-mana play" in msg for msg in coaching))
        self.assertTrue(any("if Llanowar Elves is removed" in msg for msg in coaching))
        self.assertTrue(any("expensive cards are not part of the opening plan" in msg for msg in coaching))

    def test_hypergeometric_cumulative(self):
        """Tests the hypergeometric cumulative probability function with known base cases."""
        from skills.probability import hypergeometric_cumulative
        
        # 0 successes needed -> 100% (1.0)
        self.assertEqual(hypergeometric_cumulative(0, 5, 2, 10), 1.0)
        self.assertEqual(hypergeometric_cumulative(-1, 5, 2, 10), 1.0)
        
        # Impossible bounds (e.g. n < k or K < k)
        self.assertEqual(hypergeometric_cumulative(3, 2, 5, 10), 0.0)
        self.assertEqual(hypergeometric_cumulative(3, 5, 2, 10), 0.0)
        
        # Simple exact cases
        # Draws = 1, Successes in Population = 1, Population Size = 2.
        # Chance to draw at least 1 success in 1 draw = 1/2 = 0.5.
        self.assertEqual(hypergeometric_cumulative(1, 1, 1, 2), 0.5)
        
        # Standard case check: N=40, K=17 (lands). Draws = 7. Chance to hit >= 3 lands.
        # This should return a probability between 0.0 and 1.0.
        prob = hypergeometric_cumulative(3, 7, 17, 40)
        self.assertTrue(0.0 < prob < 1.0)

    def test_hand_math_report_correctness(self):
        """Verifies build_hand_math_report generates the correct output dictionary."""
        from skills.evaluate_hand import build_hand_math_report
        
        deck = parse_decklist(self.sample_deck_path)
        hand = ["Forest", "Mountain", "Llanowar Elves", "Goblin Piker", "Giant Growth", "Centaur Courser", "Colossal Dreadmaw"]
        
        report = build_hand_math_report(deck, hand)
        self.assertIsNotNone(report)
        self.assertEqual(report["hand_lands"], 2)
        # Sample deck has 17 lands (9 Forest, 8 Mountain). Hand has 2 lands. Remaining lands = 15.
        self.assertEqual(report["deck_lands_remaining"], 15)
        self.assertEqual(report["remaining_deck_size"], 33)
        
        # Verify land drop keys exist
        self.assertIn(3, report["land_drop_chances"])
        self.assertIn(4, report["land_drop_chances"])
        self.assertIn(5, report["land_drop_chances"])
        
        # Llanowar Elves should be listed under modifiers as "Mana Creature"
        modifiers = [m["name"] for m in report["mana_modifiers"]]
        self.assertIn("Llanowar Elves", modifiers)
        
        # Verify evaluate_opening_hand integrates it
        result = evaluate_opening_hand(hand, deck)
        self.assertIsNotNone(result.get("hand_math_report"))

    def test_layered_mana_access_probabilities(self):
        """Verifies that all 4 layers (creatures, draw, search/cycling, filtering) calculate adjustments correctly."""
        import skills.evaluate_hand
        orig_metadata = skills.evaluate_hand.get_card_metadata
        
        # Override get_card_metadata to make test cards Green and castable
        def mock_get_card_metadata(name):
            meta = orig_metadata(name).copy()
            if name in ["Divination", "Landcycler Spell", "Scry Spell"]:
                meta["colors"] = ["G"]
            return meta
            
        skills.evaluate_hand.get_card_metadata = mock_get_card_metadata
        
        try:
            from skills.evaluate_hand import build_hand_math_report
            deck = parse_decklist(self.sample_deck_path)
            
            # 1. Layer 1: Mana Creatures
            hand_c = ["Forest", "Mountain", "Llanowar Elves", "Goblin Piker", "Centaur Courser", "Colossal Dreadmaw", "Volcanic Dragon"]
            report_c = build_hand_math_report(deck, hand_c)
            # Llanowar Elves is MV 1, so it is castable before turn 3, providing creature layer for Turn 3
            self.assertIsNotNone(report_c["layered_chances"][3]["creatures"])
            self.assertEqual(report_c["layered_chances"][3]["creatures"]["card_name"], "Llanowar Elves")
            # Having active Llanowar Elves on Turn 3 means we only need 2 total lands to get 3 mana access (1 Forest + 1 Mountain = 2 lands in hand).
            # So the probability of 3+ mana access should be 100% (since we already have 2 lands + active Elf)
            self.assertEqual(report_c["layered_chances"][3]["creatures"]["play"], 100.0)
            
            # 2. Layer 2: Draw Spells
            hand_d = ["Forest", "Mountain", "Divination", "Goblin Piker", "Centaur Courser", "Colossal Dreadmaw", "Volcanic Dragon"]
            report_d = build_hand_math_report(deck, hand_d)
            # Divination is MV 3, so it is castable before Turn 4.
            self.assertIsNotNone(report_d["layered_chances"][4]["draw"])
            self.assertEqual(report_d["layered_chances"][4]["draw"]["card_name"], "Divination")
            # Having a draw spell should net improve Turn 4 land drop probability over natural draws
            p_natural = report_d["layered_chances"][4]["natural"]["play"]
            p_draw = report_d["layered_chances"][4]["draw"]["play"]
            self.assertTrue(p_draw > p_natural)
            
            # 3. Layer 3: Landcycling
            hand_s = ["Forest", "Mountain", "Landcycler Spell", "Goblin Piker", "Centaur Courser", "Colossal Dreadmaw", "Volcanic Dragon"]
            report_s = build_hand_math_report(deck, hand_s)
            # Landcycler Spell has landcycling 2, so it is cyclable before Turn 3.
            self.assertIsNotNone(report_s["layered_chances"][3]["search"])
            self.assertEqual(report_s["layered_chances"][3]["search"]["card_name"], "Landcycler Spell")
            # Cycling a guaranteed land should net improve Turn 3 land drop probability over natural
            self.assertTrue(report_s["layered_chances"][3]["search"]["play"] > report_s["layered_chances"][3]["natural"]["play"])
            
            # 4. Layer 4: Filtering
            hand_f = ["Forest", "Mountain", "Scry Spell", "Goblin Piker", "Centaur Courser", "Colossal Dreadmaw", "Volcanic Dragon"]
            report_f = build_hand_math_report(deck, hand_f)
            # Scry Spell is MV 1, filters 2, so it is castable before Turn 3.
            self.assertIsNotNone(report_f["layered_chances"][3]["filtering"])
            self.assertEqual(report_f["layered_chances"][3]["filtering"]["card_name"], "Scry Spell")
            # Filtering should net improve Turn 3 land drop probability over natural
            self.assertTrue(report_f["layered_chances"][3]["filtering"]["play"] > report_f["layered_chances"][3]["natural"]["play"])
        finally:
            skills.evaluate_hand.get_card_metadata = orig_metadata

    def test_stranded_mana_creature_logic(self):
        """Verifies that uncastable mana creatures do not adjust probabilities, are labeled inactive, and have stranded warnings."""
        deck = parse_decklist(self.sample_deck_path)
        
        # 1. Forest + Llanowar Elves (castable)
        hand_active = ["Forest", "Mountain", "Llanowar Elves", "Centaur Courser", "Colossal Dreadmaw", "Volcanic Dragon", "Shock"]
        report_active = evaluate_opening_hand(hand_active, deck)["hand_math_report"]
        self.assertIsNotNone(report_active["layered_chances"][3]["creatures"])
        
        # Verify Llanowar Elves is active
        elves_active_mod = next(m for m in report_active["mana_modifiers"] if m["name"] == "Llanowar Elves")
        self.assertIn("active", elves_active_mod["categories"])
        
        # 2. Mountain + Mountain + Llanowar Elves (stranded, missing green source)
        hand_inactive = ["Mountain", "Mountain", "Llanowar Elves", "Centaur Courser", "Colossal Dreadmaw", "Volcanic Dragon", "Shock"]
        result_inactive = evaluate_opening_hand(hand_inactive, deck)
        report_inactive = result_inactive["hand_math_report"]
        
        # Llanowar Elves is not castable, so creatures layer must be None for Turn 3
        self.assertIsNone(report_inactive["layered_chances"][3]["creatures"])
        
        # Verify Llanowar Elves is inactive due to missing color
        elves_inactive_mod = next(m for m in report_inactive["mana_modifiers"] if m["name"] == "Llanowar Elves")
        self.assertIn("inactive: missing required color", elves_inactive_mod["categories"])
        
        # Verify coaching summary warnings
        coaching = result_inactive["coaching_summary"]
        self.assertTrue(any(" stranded without a green source" in msg for msg in coaching))
        self.assertFalse(any("acts as a bridge" in msg for msg in coaching))
        self.assertTrue(any("Your only immediate play is cheap interaction" in msg for msg in coaching))
        self.assertTrue(any("highly risky due to missing colors" in msg for msg in coaching))
        
        # Verify recommendation is not KEEP High
        self.assertNotEqual((result_inactive["recommendation"], result_inactive["confidence"]), ("KEEP", "High"))

    def test_color_aware_mana_access(self):
        """Verifies color-aware card access calculations under different land configurations."""
        from skills.evaluate_hand import build_hand_math_report
        deck = parse_decklist(self.sample_deck_path)
        
        # 1. Mountain, Mountain, Llanowar Elves
        # Llanowar Elves needs green, but we only have Mountains (no green sources).
        hand1 = ["Mountain", "Mountain", "Llanowar Elves", "Centaur Courser", "Colossal Dreadmaw", "Volcanic Dragon", "Shock"]
        report1 = build_hand_math_report(deck, hand1)
        elves1 = next(c for c in report1["color_aware_chances"] if c["name"] == "Llanowar Elves")
        self.assertEqual(elves1["chance_required_color_by_curve_turn_on_play"], 0.0)
        self.assertAlmostEqual(elves1["chance_required_color_by_curve_turn_on_draw"], 27.3, delta=0.5)
        self.assertEqual(elves1["chance_color_and_land_access_by_curve_turn_on_play"], 0.0)
        self.assertAlmostEqual(elves1["chance_color_and_land_access_by_curve_turn_on_draw"], 27.3, delta=0.5)
        
        # 2. Forest, Mountain, Llanowar Elves
        # Llanowar Elves is active since we have a Forest.
        hand2 = ["Forest", "Mountain", "Llanowar Elves", "Centaur Courser", "Colossal Dreadmaw", "Volcanic Dragon", "Shock"]
        report2 = build_hand_math_report(deck, hand2)
        elves2 = next(c for c in report2["color_aware_chances"] if c["name"] == "Llanowar Elves")
        self.assertEqual(elves2["chance_required_color_by_curve_turn_on_play"], 100.0)
        self.assertEqual(elves2["chance_required_color_by_curve_turn_on_draw"], 100.0)
        self.assertEqual(elves2["chance_color_and_land_access_by_curve_turn_on_play"], 100.0)
        self.assertEqual(elves2["chance_color_and_land_access_by_curve_turn_on_draw"], 100.0)
        
        # 3. Shock with Mountain in hand
        # Shock needs Red, which is already available.
        shock2 = next(c for c in report2["color_aware_chances"] if c["name"] == "Shock")
        self.assertEqual(shock2["chance_required_color_by_curve_turn_on_play"], 100.0)
        self.assertEqual(shock2["chance_required_color_by_curve_turn_on_draw"], 100.0)
        self.assertEqual(shock2["chance_color_and_land_access_by_curve_turn_on_play"], 100.0)
        self.assertEqual(shock2["chance_color_and_land_access_by_curve_turn_on_draw"], 100.0)
        
        # 4. Centaur Courser with no Forest
        # Needs Green (missing) and 3 lands. Land access by Turn 3 is high, but Green access is lower.
        # Combined should be the lower (Green access).
        hand4 = ["Mountain", "Mountain", "Llanowar Elves", "Centaur Courser", "Colossal Dreadmaw", "Volcanic Dragon", "Shock"]
        report4 = build_hand_math_report(deck, hand4)
        courser4 = next(c for c in report4["color_aware_chances"] if c["name"] == "Centaur Courser")
        
        self.assertAlmostEqual(courser4["chance_enough_lands_by_curve_turn_on_play"], 71.0, delta=0.5)
        self.assertAlmostEqual(courser4["chance_required_color_by_curve_turn_on_play"], 47.7, delta=0.5)
        self.assertAlmostEqual(courser4["chance_color_and_land_access_by_curve_turn_on_play"], 47.7, delta=0.5)

    def test_card_access_timeline(self):
        """Verifies card access timeline calculations (On Curve / +1 / +2)."""
        from skills.evaluate_hand import build_hand_math_report
        deck = parse_decklist(self.sample_deck_path)
        
        hand = ["Mountain", "Mountain", "Llanowar Elves", "Centaur Courser", "Colossal Dreadmaw", "Volcanic Dragon", "Shock"]
        report = build_hand_math_report(deck, hand)
        timelines = report["card_access_timelines"]
        
        # 1. Llanowar Elves shows 0.0% play / about 27.3% draw on Turn 1
        elves = next(t for t in timelines if t["name"] == "Llanowar Elves")
        self.assertEqual(elves["on_curve_play"], 0.0)
        self.assertAlmostEqual(elves["on_curve_draw"], 27.3, delta=0.5)
        
        # 2. The same Llanowar Elves shows improved access by Turn 2 and Turn 3
        self.assertAlmostEqual(elves["plus_1_play"], 27.3, delta=0.5)
        self.assertAlmostEqual(elves["plus_1_draw"], 47.7, delta=0.5)
        self.assertAlmostEqual(elves["plus_2_play"], 47.7, delta=0.5)
        self.assertAlmostEqual(elves["plus_2_draw"], 62.9, delta=0.5)
        
        # 3. Shock with Mountain in hand is 100% on curve
        shock = next(t for t in timelines if t["name"] == "Shock")
        self.assertEqual(shock["on_curve_play"], 100.0)
        self.assertEqual(shock["on_curve_draw"], 100.0)
        
        # 4. Volcanic Dragon (6-drop, correct color but insufficient lands) is included
        dragon = next(t for t in timelines if t["name"] == "Volcanic Dragon")
        self.assertAlmostEqual(dragon["on_curve_play"], 11.6, delta=0.5)
        self.assertAlmostEqual(dragon["on_curve_draw"], 24.2, delta=0.5)
        self.assertTrue(dragon["plus_1_play"] > dragon["on_curve_play"])
        self.assertTrue(dragon["plus_2_play"] > dragon["plus_1_play"])

    def test_colored_pip_requirements(self):
        """Verifies colored pip requirements (e.g. GG/RR) and active mana modifier assistance."""
        from skills.evaluate_hand import build_hand_math_report
        deck = parse_decklist(self.sample_deck_path)
        
        # 1. A card requiring GG is not treated as color-ready with only one Forest.
        hand1 = ["Forest", "Mountain", "Llanowar Elves", "Centaur Courser", "Colossal Dreadmaw", "Volcanic Dragon", "Shock"]
        report1 = build_hand_math_report(deck, hand1)
        dreadmaw_land_only = next(c for c in report1["color_aware_chances"] if c["name"] == "Colossal Dreadmaw")
        self.assertLess(dreadmaw_land_only["chance_required_color_by_curve_turn_on_play"], 100.0)
        
        # 2. A card requiring GG is color-ready with two Forests.
        hand2 = ["Forest", "Forest", "Mountain", "Centaur Courser", "Colossal Dreadmaw", "Volcanic Dragon", "Shock"]
        report2 = build_hand_math_report(deck, hand2)
        dreadmaw_2_forests = next(c for c in report2["color_aware_chances"] if c["name"] == "Colossal Dreadmaw")
        self.assertEqual(dreadmaw_2_forests["chance_required_color_by_curve_turn_on_play"], 100.0)
        
        # 3. A card requiring GG can become color-ready with one Forest plus active Llanowar Elves on later turns.
        dreadmaw_adjusted = next(c for c in report1["modifier_adjusted_chances"] if c["name"] == "Colossal Dreadmaw")
        self.assertEqual(dreadmaw_adjusted["chance_required_color_by_curve_turn_on_play"], 100.0)
        self.assertEqual(dreadmaw_adjusted["chance_required_color_by_curve_turn_on_draw"], 100.0)
        
        # 4. Mountain, Mountain, Llanowar Elves does not make green cards color-ready because Elf is inactive.
        hand4 = ["Mountain", "Mountain", "Llanowar Elves", "Centaur Courser", "Colossal Dreadmaw", "Volcanic Dragon", "Shock"]
        report4 = build_hand_math_report(deck, hand4)
        dreadmaw_inactive = next(c for c in report4["modifier_adjusted_chances"] if c["name"] == "Colossal Dreadmaw")
        self.assertLess(dreadmaw_inactive["chance_required_color_by_curve_turn_on_play"], 100.0)
        
        # 5. Existing single-pip cards like Shock still work normally.
        shock = next(c for c in report1["color_aware_chances"] if c["name"] == "Shock")
        self.assertEqual(shock["chance_required_color_by_curve_turn_on_play"], 100.0)

    def _build_cli_report(self, hand):
        import main as coach_cli
        from skills.evaluate_hand import build_hand_math_report
        deck = parse_decklist(self.sample_deck_path)
        result = evaluate_opening_hand(hand)
        report = build_hand_math_report(deck, hand)
        return coach_cli, report, result

    def _capture_output(self, func, *args):
        buf = io.StringIO()
        with redirect_stdout(buf):
            func(*args)
        return buf.getvalue()


    def test_parse_hand_selection_accepts_saved_number_hand(self):
        """Saved hand strings should use the same numbered card mapping as interactive input."""
        import main as coach_cli
        from skills.parse_deck import parse_decklist

        deck = parse_decklist("data/demo_msh_deck.txt")
        hand, play_draw = coach_cli.parse_hand_selection(deck, "p 1, 2, 3, 4, 5, 8, 12")

        self.assertEqual(play_draw, "play")
        self.assertEqual(hand, ["A.I.M. Scientists", "Atlantis Attacks", "Avengers Tower", "Bold Biochemist", "Brave Brawler", "Island", "Plains"])

    def test_run_saved_hand_prints_compact_output_without_prompt(self):
        """The --hand harness path should evaluate compact output without interactive prompts."""
        import main as coach_cli
        from skills.parse_deck import parse_decklist

        deck = parse_decklist("data/demo_msh_deck.txt")
        output = self._capture_output(coach_cli.run_saved_hand, deck, "p 1, 2, 3, 4, 5, 8, 12")

        self.assertIn("Selected hand:", output)
        self.assertIn("A.I.M. Scientists has Basic landcycling {2}", output)
        self.assertIn("Atlantis Attacks is expensive top-end; access by turn 7: 19.2% play", output)
        self.assertNotIn("Enter your 7-card opening hand", output)

    def test_run_demo_hands_reads_multiple_saved_hands(self):
        """The demo-hands harness should run each non-comment hand line."""
        import main as coach_cli
        import shutil
        from pathlib import Path
        from skills.parse_deck import parse_decklist

        tmp_path = Path(".test_demo_hands_tmp")
        tmp_path.mkdir(exist_ok=True)
        self.addCleanup(lambda: shutil.rmtree(tmp_path, ignore_errors=True))
        demo_path = tmp_path / "demo_hands.txt"
        demo_path.write_text("# comment\np 3, 4, 5, 7, 8, 12, 13\nd 2, 8, 12, 20, 21, 24, 24\n", encoding="utf-8")

        deck = parse_decklist("data/demo_msh_deck.txt")
        output = self._capture_output(coach_cli.run_demo_hands, deck, str(demo_path))

        self.assertIn("DEMO HAND 1: p 3, 4, 5, 7, 8, 12, 13", output)
        self.assertIn("DEMO HAND 2: d 2, 8, 12, 20, 21, 24, 24", output)
        self.assertEqual(output.count("Selected hand:"), 2)
    def test_hand_input_without_prefix_preserves_card_name_input(self):
        """Card-name input without prefix should still work and report no play/draw choice."""
        import main as coach_cli
        deck = parse_decklist(self.sample_deck_path)
        original_input = __builtins__["input"] if isinstance(__builtins__, dict) else __builtins__.input
        try:
            if isinstance(__builtins__, dict):
                __builtins__["input"] = lambda _prompt="": "Forest, Mountain, Llanowar Elves, Goblin Piker, Giant Growth, Centaur Courser, Colossal Dreadmaw"
            else:
                __builtins__.input = lambda _prompt="": "Forest, Mountain, Llanowar Elves, Goblin Piker, Giant Growth, Centaur Courser, Colossal Dreadmaw"
            with redirect_stdout(io.StringIO()):
                hand, play_draw = coach_cli.get_hand_from_user(deck, return_play_draw=True)
        finally:
            if isinstance(__builtins__, dict):
                __builtins__["input"] = original_input
            else:
                __builtins__.input = original_input

        self.assertEqual(play_draw, None)
        self.assertEqual(len(hand), 7)
        self.assertIn("Forest", hand)
        self.assertIn("Colossal Dreadmaw", hand)

    def test_hand_input_accepts_play_draw_prefixes(self):
        """Hand input should accept p/d prefixes with or without colon."""
        import main as coach_cli
        self.assertEqual(coach_cli.parse_play_draw_prefix("p 1, 2, 3"), ("play", "1, 2, 3"))
        self.assertEqual(coach_cli.parse_play_draw_prefix("p: 1, 2, 3"), ("play", "1, 2, 3"))
        self.assertEqual(coach_cli.parse_play_draw_prefix("d 1, 2, 3"), ("draw", "1, 2, 3"))
        self.assertEqual(coach_cli.parse_play_draw_prefix("d: 1, 2, 3"), ("draw", "1, 2, 3"))
        self.assertEqual(coach_cli.parse_play_draw_prefix("x 1, 2, 3"), (None, "x 1, 2, 3"))

    def test_compact_output_without_prefix_keeps_play_draw_probabilities(self):
        """No prefix should preserve current compact play/draw probability output."""
        hand = ["Forest", "Mountain", "Centaur Courser", "Colossal Dreadmaw", "Colossal Dreadmaw", "Volcanic Dragon", "Volcanic Dragon"]
        coach_cli, report, result = self._build_cli_report(hand)
        output = self._capture_output(coach_cli.print_compact_report, report, result, hand)

        self.assertIn("Centaur Courser needs land 3 by T3: 71.0% play / 85.0% draw", output)

    def test_compact_output_play_prefix_shows_only_play_probabilities(self):
        """Play prefix should show only play-side compact probabilities."""
        hand = ["Forest", "Mountain", "Centaur Courser", "Colossal Dreadmaw", "Colossal Dreadmaw", "Volcanic Dragon", "Volcanic Dragon"]
        coach_cli, report, result = self._build_cli_report(hand)
        output = self._capture_output(coach_cli.print_compact_report, report, result, hand, "play")

        self.assertIn("Centaur Courser needs land 3 by T3: 71.0% play", output)
        self.assertNotIn("85.0% draw", output)
        self.assertNotIn("% draw", output)

    def test_compact_output_draw_prefix_shows_only_draw_probabilities(self):
        """Draw prefix should show only draw-side compact probabilities."""
        hand = ["Forest", "Mountain", "Centaur Courser", "Colossal Dreadmaw", "Colossal Dreadmaw", "Volcanic Dragon", "Volcanic Dragon"]
        coach_cli, report, result = self._build_cli_report(hand)
        output = self._capture_output(coach_cli.print_compact_report, report, result, hand, "draw")

        self.assertIn("Centaur Courser needs land 3 by T3: 85.0% draw", output)
        self.assertNotIn("71.0% play", output)
        self.assertNotIn("% play", output)


    def test_available_card_display_shows_mana_costs(self):
        """Available-card display should show mana costs instead of only mana values."""
        import main as coach_cli
        deck = parse_decklist(self.sample_deck_path)
        original_input = __builtins__["input"] if isinstance(__builtins__, dict) else __builtins__.input
        try:
            if isinstance(__builtins__, dict):
                __builtins__["input"] = lambda _prompt="": "1, 2, 3, 4, 5, 6, 7"
            else:
                __builtins__.input = lambda _prompt="": "1, 2, 3, 4, 5, 6, 7"
            output = self._capture_output(coach_cli.get_hand_from_user, deck)
        finally:
            if isinstance(__builtins__, dict):
                __builtins__["input"] = original_input
            else:
                __builtins__.input = original_input

        self.assertIn("Colossal Dreadmaw (Creature - Cost: 4GG)", output)
        self.assertIn("Goblin Piker (Creature - Cost: 1R)", output)

    def test_compact_output_omits_detailed_headers(self):
        """Default compact report should not include the verbose report sections."""
        hand = ["Forest", "Mountain", "Llanowar Elves", "Goblin Piker", "Giant Growth", "Centaur Courser", "Colossal Dreadmaw"]
        coach_cli, report, result = self._build_cli_report(hand)
        output = self._capture_output(coach_cli.print_compact_report, report, result, hand)

        self.assertIn("HAND SUMMARY", output)
        self.assertNotIn("Generic Land-Count Access by Curve Turn", output)
        self.assertNotIn("Color-Aware Card Access by Curve Turn", output)
        self.assertNotIn("Card Access Timeline: On Curve / +1 / +2", output)
        self.assertNotIn("Modifier-Adjusted Card Access by Curve Turn", output)
        self.assertNotIn("Land Drop Odds", output)
        self.assertNotIn("Lands in hand:", output)
        self.assertNotIn("Current land colors available:", output)

    def test_verbose_output_keeps_detailed_headers(self):
        """Verbose report should preserve detailed report sections."""
        hand = ["Forest", "Mountain", "Llanowar Elves", "Goblin Piker", "Giant Growth", "Centaur Courser", "Colossal Dreadmaw"]
        coach_cli, report, _ = self._build_cli_report(hand)
        output = self._capture_output(coach_cli.print_verbose_report, report)

        self.assertIn("HAND MATH REPORT", output)
        self.assertIn("Generic Land-Count Access by Curve Turn", output)
        self.assertIn("Color-Aware Card Access by Curve Turn", output)
        self.assertIn("Card Access Timeline: On Curve / +1 / +2", output)
        self.assertIn("Land Drop Probabilities", output)
        self.assertIn("Lands in hand:", output)


    def test_compact_output_keeps_relevant_access_odds(self):
        """Compact output should keep land odds when tied to a specific bottleneck."""
        hand = ["Forest", "Mountain", "Centaur Courser", "Colossal Dreadmaw", "Colossal Dreadmaw", "Volcanic Dragon", "Volcanic Dragon"]
        coach_cli, report, result = self._build_cli_report(hand)
        output = self._capture_output(coach_cli.print_compact_report, report, result, hand)

        self.assertNotIn("Land Drop Odds", output)
        self.assertIn("Centaur Courser needs land 3 by T3: 71.0% play / 85.0% draw", output)
        self.assertIn("4x 6-drops are low access by turn 6: 11.6% play / 24.2% draw", output)

    def test_compact_output_describes_seven_drop_by_turn_seven(self):
        """Seven-mana real-deck cards should report top-end access by their curve turn."""
        import main as coach_cli
        from skills.evaluate_hand import build_hand_math_report, evaluate_opening_hand
        from skills.parse_deck import parse_decklist

        deck = parse_decklist("data/demo_msh_deck.txt")
        hand = ["Island", "Plains", "Atlantis Attacks", "Bold Biochemist", "Brave Brawler", "Depower", "Helicarrier Strike"]
        report = build_hand_math_report(deck, hand)
        result = evaluate_opening_hand(hand)
        output = self._capture_output(coach_cli.print_compact_report, report, result, hand)

        self.assertIn("Atlantis Attacks is expensive top-end; access by turn 7", output)
        self.assertNotIn("Atlantis Attacks is expensive top-end; access by turn 6", output)
        self.assertNotIn("Atlantis Attacks is low access by turn 6", output)
        self.assertNotIn("Atlantis Attacks needs land 6 by T6", output)
        self.assertNotIn("active Llanowar Elves", output)
        self.assertNotIn("Turn 3 land access improves with Llanowar Elves", output)

    def test_compact_output_describes_eight_drop_by_turn_eight(self):
        """Eight-mana cards should report top-end access by turn 8 when metadata supports it."""
        import main as coach_cli
        from skills.evaluate_hand import build_hand_math_report, evaluate_opening_hand

        deck = (["Island"] * 8 + ["Plains"] * 8 + ["Forest"] * 8 +
                ["The Ten Rings", "Bold Biochemist", "Brave Brawler", "Depower", "Helicarrier Strike"])
        hand = ["Island", "Plains", "The Ten Rings", "Bold Biochemist", "Brave Brawler", "Depower", "Helicarrier Strike"]
        report = build_hand_math_report(deck, hand)
        result = evaluate_opening_hand(hand)
        output = self._capture_output(coach_cli.print_compact_report, report, result, hand)

        self.assertIn("The Ten Rings is expensive top-end; access by turn 8", output)
        self.assertNotIn("The Ten Rings is expensive top-end; access by turn 6", output)
        self.assertNotIn("The Ten Rings is low access by turn 6", output)

    def test_basic_landcycling_does_not_label_top_end_as_turn_six_acceleration(self):
        """Basic landcycling should not make a seven-drop display as accelerated turn-6 access."""
        import main as coach_cli
        from skills.evaluate_hand import build_hand_math_report, evaluate_opening_hand
        from skills.parse_deck import parse_decklist

        deck = parse_decklist("data/demo_msh_deck.txt")
        hand = ["Island", "Plains", "A.I.M. Scientists", "Atlantis Attacks", "Bold Biochemist", "Depower", "Helicarrier Strike"]
        report = build_hand_math_report(deck, hand)
        result = evaluate_opening_hand(hand)
        output = self._capture_output(coach_cli.print_compact_report, report, result, hand)

        self.assertIn("Atlantis Attacks is expensive top-end; access by turn 7", output)
        self.assertNotIn("Atlantis Attacks is expensive top-end; access by turn 6", output)
        self.assertNotIn("active Llanowar Elves", output)
        self.assertNotIn("Turn 3 land access improves with Llanowar Elves", output)
    def test_compact_output_shows_basic_landcycler_role_note(self):
        """Selected basic landcyclers should show compact role notes from audited tags."""
        import main as coach_cli
        from skills.evaluate_hand import build_hand_math_report, evaluate_opening_hand
        from skills.parse_deck import parse_decklist

        deck = parse_decklist("data/demo_msh_deck.txt")
        hand = ["A.I.M. Scientists", "Atlantis Attacks", "Avengers Tower", "Bold Biochemist", "Brave Brawler", "Island", "Plains"]
        report = build_hand_math_report(deck, hand)
        result = evaluate_opening_hand(hand)
        output = self._capture_output(coach_cli.print_compact_report, report, result, hand, "play")

        self.assertIn("Card Role Notes:", output)
        self.assertIn("A.I.M. Scientists has Basic landcycling {2}", output)
        self.assertIn("instead of needing to be cast as a 4-drop", output)

    def test_reachable_basic_landcycler_is_not_main_mana_bottleneck(self):
        """A reachable landcycling cost should keep the card out of displayed mana bottlenecks."""
        import main as coach_cli
        from skills.evaluate_hand import build_hand_math_report, evaluate_opening_hand
        from skills.parse_deck import parse_decklist

        deck = parse_decklist("data/demo_msh_deck.txt")
        hand = ["A.I.M. Scientists", "Atlantis Attacks", "Avengers Tower", "Bold Biochemist", "Brave Brawler", "Island", "Plains"]
        report = build_hand_math_report(deck, hand)
        result = evaluate_opening_hand(hand)
        output = self._capture_output(coach_cli.print_compact_report, report, result, hand, "play")

        self.assertIn("Needs more mana: Atlantis Attacks", output)
        self.assertNotIn("Needs more mana: A.I.M. Scientists", output)
        self.assertNotIn("A.I.M. Scientists needs land 4 by T4", output)
        self.assertIn("Atlantis Attacks is expensive top-end; access by turn 7", output)

    def test_basic_landcycling_does_not_create_mana_acceleration_text(self):
        """Basic landcycling notes should not look like Llanowar-style acceleration."""
        import main as coach_cli
        from skills.evaluate_hand import build_hand_math_report, evaluate_opening_hand
        from skills.parse_deck import parse_decklist

        deck = parse_decklist("data/demo_msh_deck.txt")
        hand = ["A.I.M. Scientists", "Atlantis Attacks", "Avengers Tower", "Bold Biochemist", "Brave Brawler", "Island", "Plains"]
        report = build_hand_math_report(deck, hand)
        result = evaluate_opening_hand(hand)
        output = self._capture_output(coach_cli.print_compact_report, report, result, hand, "play")

        self.assertIn("Mana Modifiers:\n- None", output)
        self.assertNotIn("active Llanowar Elves", output)
        self.assertNotIn("Turn 3 land access improves with Llanowar Elves", output)
        self.assertNotIn("accessible with active Llanowar Elves", output)

    def test_default_sample_compact_output_still_works_without_role_notes(self):
        """The default sample deck should keep compact output working without real-card role notes."""
        hand = ["Forest", "Mountain", "Centaur Courser", "Colossal Dreadmaw", "Colossal Dreadmaw", "Volcanic Dragon", "Volcanic Dragon"]
        coach_cli, report, result = self._build_cli_report(hand)
        output = self._capture_output(coach_cli.print_compact_report, report, result, hand)

        self.assertNotIn("Card Role Notes:", output)
        self.assertIn("4x 6-drops are low access by turn 6", output)
    def test_compact_output_collapses_duplicate_cards(self):
        """Compact output should collapse duplicate card names in access summaries."""
        hand = ["Forest", "Mountain", "Centaur Courser", "Colossal Dreadmaw", "Colossal Dreadmaw", "Volcanic Dragon", "Volcanic Dragon"]
        coach_cli, report, result = self._build_cli_report(hand)
        output = self._capture_output(coach_cli.print_compact_report, report, result, hand)

        self.assertIn("2x Colossal Dreadmaw", output)
        self.assertIn("2x Volcanic Dragon", output)
        self.assertIn("4x 6-drops", output)

    def test_verbose_generic_access_no_longer_says_already_castable(self):
        """Generic land-count access should use total-mana wording instead of castable wording."""
        hand = ["Forest", "Mountain", "Llanowar Elves", "Goblin Piker", "Giant Growth", "Centaur Courser", "Colossal Dreadmaw"]
        coach_cli, report, _ = self._build_cli_report(hand)
        output = self._capture_output(coach_cli.print_verbose_report, report)

        self.assertNotIn("Already castable", output)
        self.assertIn("Enough total mana now", output)

    def test_compact_output_shows_inactive_llanowar_elves(self):
        """Compact output should show stranded Llanowar Elves as inactive."""
        hand = ["Mountain", "Mountain", "Llanowar Elves", "Shock", "Centaur Courser", "Colossal Dreadmaw", "Volcanic Dragon"]
        coach_cli, report, result = self._build_cli_report(hand)
        output = self._capture_output(coach_cli.print_compact_report, report, result, hand)

        self.assertIn("Llanowar Elves inactive: missing green", output)
        self.assertIn("Forest access timeline for Llanowar Elves", output)
        self.assertNotIn("Centaur Courser needs land 3", output)
        self.assertIn("Centaur Courser color access issue", output)

    def test_compact_output_uses_modifier_adjusted_bottlenecks(self):
        """Active Llanowar Elves should remove accessible cards from mana bottlenecks."""
        hand = ["Centaur Courser", "Colossal Dreadmaw", "Forest", "Giant Growth", "Goblin Piker", "Llanowar Elves", "Mountain"]
        coach_cli, report, result = self._build_cli_report(hand)
        output = self._capture_output(coach_cli.print_compact_report, report, result, hand)

        self.assertNotIn("Needs more mana: Centaur Courser", output)
        self.assertNotIn("Centaur Courser needs land 3", output)
        self.assertIn("Centaur Courser is accessible with active Llanowar Elves", output)
        self.assertIn("Colossal Dreadmaw improves with active Llanowar Elves but still needs more lands", output)
        self.assertIn("Colossal Dreadmaw is low access by turn 6", output)
        self.assertNotIn("Colossal Dreadmaw are low access", output)


    def test_compact_output_hides_modifier_line_without_improvement(self):
        """Compact output should not mention active modifier adjustments when no modifier improves access."""
        hand = ["Forest", "Mountain", "Centaur Courser", "Colossal Dreadmaw", "Colossal Dreadmaw", "Volcanic Dragon", "Volcanic Dragon"]
        coach_cli, report, result = self._build_cli_report(hand)
        output = self._capture_output(coach_cli.print_compact_report, report, result, hand)

        self.assertNotIn("With active Llanowar Elves", output)
        self.assertNotIn("Modifier-Adjusted Card Access by Curve Turn", output)

    def test_active_llanowar_consistency_in_compact_output(self):
        """Active Llanowar Elves should be treated as active and should not be described as stranded."""
        hand = ["Forest", "Mountain", "Llanowar Elves", "Goblin Piker", "Giant Growth", "Centaur Courser", "Colossal Dreadmaw"]
        coach_cli, report, result = self._build_cli_report(hand)
        output = self._capture_output(coach_cli.print_compact_report, report, result, hand)

        self.assertIn("Llanowar Elves active", output)
        self.assertNotIn("Llanowar Elves inactive", output)
        self.assertNotIn("stranded without a green source", output)
        self.assertIn("Centaur Courser is accessible with active Llanowar Elves", output)

    def test_stranded_llanowar_counts_green_sources_as_live_draws(self):
        """A missing green source should strand Llanowar Elves and make Forests meaningful live draws."""
        deck = parse_decklist(self.sample_deck_path)
        hand = ["Mountain", "Mountain", "Llanowar Elves", "Shock", "Centaur Courser", "Colossal Dreadmaw", "Volcanic Dragon"]
        result = evaluate_opening_hand(hand, deck)
        live = result["hand_math_report"]["live_draws"]

        self.assertIn("Llanowar Elves would normally improve this hand", " ".join(result["coaching_summary"]))
        self.assertIn("missing color source", live["reasons"])
        self.assertGreaterEqual(live["reasons"]["missing color source"], 1)

    def test_compact_output_uses_v3_summary_without_contradiction(self):
        """Compact output should show baseline, functionality, live draws, and hit/miss logic."""
        hand = ["Forest", "Mountain", "Centaur Courser", "Colossal Dreadmaw", "Colossal Dreadmaw", "Volcanic Dragon", "Volcanic Dragon"]
        coach_cli, report, result = self._build_cli_report(hand)
        output = self._capture_output(coach_cli.print_compact_report, report, result, hand)

        self.assertIn("Baseline: 7 cards", output)
        self.assertIn("random 6", output)
        self.assertIn("Live Draws:", output)
        self.assertIn("meaningful repair/improvement", output)
        self.assertIn("Functionality:", output)
        self.assertIn("Hit case:", output)
        self.assertIn("Miss case:", output)

    def test_live_draw_and_card_grammar(self):
        """Singular and plural live draw/card wording should agree."""
        from skills.evaluate_hand import pluralize
        import main as coach_cli

        self.assertEqual(pluralize(1, "card"), "card")
        self.assertEqual(pluralize(2, "card"), "cards")
        one = {"count": 1, "hit_rate_by_turn_3": {"play": 0, "draw": 0}}
        two = {"count": 2, "hit_rate_by_turn_3": {"play": 0, "draw": 0}}
        self.assertIn("1 meaningful repair/improvement draw", coach_cli.format_live_draw_line(one))
        self.assertIn("2 meaningful repair/improvement draws", coach_cli.format_live_draw_line(two))

    def test_strong_functional_keep_suppresses_live_draw_count(self):
        """Clearly functional high-confidence keeps should not be framed around live-draw math."""
        import main as coach_cli
        from skills.evaluate_hand import build_hand_math_report, evaluate_opening_hand

        deck = parse_decklist("data/demo_msh_deck.txt")
        hand = ["Island", "Plains", "Avengers Tower", "A.I.M. Scientists", "Atlantis Attacks", "Bold Biochemist", "Brave Brawler"]
        result = evaluate_opening_hand(hand)
        report = build_hand_math_report(deck, hand, result["recommendation"], result["confidence"])
        output = self._capture_output(coach_cli.print_compact_report, report, result, hand, "play")

        self.assertEqual(result["recommendation"], "KEEP")
        self.assertEqual(result["confidence"], "High")
        self.assertIn("Live Draws: Not required", output)
        self.assertIn("Draw quality: High", output)
        self.assertIn("Hit/miss case: No specific hit is needed", output)
        self.assertNotIn("meaningful repair/improvement draws by Turn 3", output)
        self.assertNotIn("another mana source unlocks", output)

    def test_borderline_missing_color_keeps_live_draw_math(self):
        """Borderline missing-color hands should still show repair/improvement draw math."""
        hand = ["Mountain", "Mountain", "Llanowar Elves", "Shock", "Centaur Courser", "Colossal Dreadmaw", "Volcanic Dragon"]
        coach_cli, report, result = self._build_cli_report(hand)
        output = self._capture_output(coach_cli.print_compact_report, report, result, hand, "play")

        self.assertEqual(result["recommendation"], "BORDERLINE")
        self.assertIn("Live Draws:", output)
        self.assertIn("meaningful repair/improvement draws by Turn 3", output)
        self.assertIn("finding the missing color", output)
        self.assertIn("only one card is currently castable", output)

    def test_top_heavy_live_draws_do_not_count_expensive_threats(self):
        """Top-heavy repair outs should not include extra expensive threats as live draws."""
        deck = parse_decklist(self.sample_deck_path)
        hand = ["Forest", "Mountain", "Centaur Courser", "Colossal Dreadmaw", "Colossal Dreadmaw", "Volcanic Dragon", "Volcanic Dragon"]
        result = evaluate_opening_hand(hand, deck)
        live_cards = result["hand_math_report"]["live_draws"]["cards"]

        self.assertNotIn("Colossal Dreadmaw", live_cards)
        self.assertNotIn("Volcanic Dragon", live_cards)
        self.assertIn("Shock", live_cards)
        self.assertIn("Goblin Piker", live_cards)

    def test_one_land_on_draw_shows_turn_two_critical_hit(self):
        """One-landers on the draw should focus on land 2 by Turn 2."""
        import main as coach_cli
        from skills.evaluate_hand import build_hand_math_report, evaluate_opening_hand

        deck = parse_decklist(self.sample_deck_path)
        hand = ["Forest", "Llanowar Elves", "Giant Growth", "Centaur Courser", "Colossal Dreadmaw", "Shock", "Goblin Piker"]
        result = evaluate_opening_hand(hand, play_draw="draw")
        report = build_hand_math_report(deck, hand, result["recommendation"], result["confidence"], "draw")
        output = self._capture_output(coach_cli.print_compact_report, report, result, hand, "draw")

        self.assertIn("Critical Hit: needs land 2 by Turn 2 on the draw", output)
        self.assertIn("same two-draw window as the play-by-Turn-3 calculation", output)
        self.assertIn("lands/mana sources can provide the second mana source", output)
        self.assertIn("drawing land 2 by Turn 2 makes the hand functional", output)
        self.assertIn("missing land 2 by Turn 2 is costly", output)

    def test_one_land_on_draw_uses_two_draw_probability_window(self):
        """Critical hit odds should use the same two-draw window as play by Turn 3."""
        from skills.evaluate_hand import build_hand_math_report, evaluate_opening_hand
        from skills.probability import hypergeometric_cumulative

        deck = parse_decklist(self.sample_deck_path)
        hand = ["Forest", "Llanowar Elves", "Giant Growth", "Centaur Courser", "Colossal Dreadmaw", "Shock", "Goblin Piker"]
        result = evaluate_opening_hand(hand, play_draw="draw")
        report = build_hand_math_report(deck, hand, result["recommendation"], result["confidence"], "draw")
        critical = report["critical_hit"]
        expected = round(hypergeometric_cumulative(1, 2, critical["live_source_count"], report["remaining_deck_size"]) * 100, 1)

        self.assertEqual(critical["draw_steps"], 2)
        self.assertEqual(critical["equivalent_window"], "play by Turn 3")
        self.assertEqual(critical["probability"], expected)

    def test_one_land_on_play_remains_more_skeptical(self):
        """The special Turn 2 critical window should not appear for one-landers on the play."""
        import main as coach_cli
        from skills.evaluate_hand import build_hand_math_report, evaluate_opening_hand

        deck = parse_decklist(self.sample_deck_path)
        hand = ["Forest", "Llanowar Elves", "Giant Growth", "Centaur Courser", "Colossal Dreadmaw", "Shock", "Goblin Piker"]
        result = evaluate_opening_hand(hand, play_draw="play")
        report = build_hand_math_report(deck, hand, result["recommendation"], result["confidence"], "play")
        output = self._capture_output(coach_cli.print_compact_report, report, result, hand, "play")

        self.assertEqual(result["recommendation"], "BORDERLINE")
        self.assertEqual(result["confidence"], "Low")
        self.assertNotIn("Critical Hit:", output)
        self.assertIn("meaningful repair/improvement draws by Turn 3", output)

    def test_one_land_on_draw_with_cheap_play_is_borderline(self):
        """A supported one-lander on the draw can stay in the decision space."""
        hand = ["Forest", "Llanowar Elves", "Giant Growth", "Centaur Courser", "Colossal Dreadmaw", "Shock", "Goblin Piker"]
        result = evaluate_opening_hand(hand, play_draw="draw")

        self.assertEqual(result["recommendation"], "BORDERLINE")
        self.assertEqual(result["confidence"], "Medium")
        self.assertTrue(any("land 2 by Turn 2" in reason for reason in result["reasons"] + result["risks"]))

    def test_one_land_on_draw_no_cheap_play_remains_mulligan(self):
        """A one-lander without an active cheap play should stay a mulligan even on the draw."""
        hand = ["Mountain", "Llanowar Elves", "Centaur Courser", "Volcanic Dragon", "Colossal Dreadmaw", "Giant Growth", "Centaur Courser"]
        result = evaluate_opening_hand(hand, play_draw="draw")

        self.assertEqual(result["recommendation"], "MULLIGAN")
        self.assertEqual(result["confidence"], "High")

    def test_baseline_comparison_close_to_grammar(self):
        """Baseline summaries should not say close to than."""
        hand = ["Mountain", "Mountain", "Llanowar Elves", "Shock", "Centaur Courser", "Colossal Dreadmaw", "Volcanic Dragon"]
        summary = evaluate_opening_hand(hand)["baseline_comparison"]["summary"]

        self.assertIn("close to a random six", summary)
        self.assertNotIn("close to than", summary)

    def test_six_card_two_land_coherent_hand_is_likely_keep(self):
        """Six-card 2-landers with a coherent early plan should be likely keeps."""
        hand = ["Forest", "Mountain", "Llanowar Elves", "Goblin Piker", "Shock", "Centaur Courser"]
        result = evaluate_opening_hand(hand)

        self.assertEqual(result["recommendation"], "KEEP")
        self.assertIn("random five", " ".join(result["reasons"] + [result["baseline_comparison"]["summary"]]))

    def test_five_card_coherent_hand_keeps_lower_standard(self):
        """Five-card coherent hands should be kept more often than a strict seven-card standard."""
        hand = ["Forest", "Mountain", "Shock", "Goblin Piker", "Centaur Courser"]
        result = evaluate_opening_hand(hand)

        self.assertEqual(result["recommendation"], "KEEP")
        self.assertIn("random four", " ".join(result["reasons"] + [result["baseline_comparison"]["summary"]]))

    def test_verbose_flag_parser(self):
        """CLI parser should accept --verbose."""
        import main as coach_cli
        args = coach_cli.parse_args(["--verbose"])
        self.assertTrue(args.verbose)

    def _write_card_stats_fixture(self, text, encoding="utf-8"):
        import shutil
        from pathlib import Path

        tmp_path = Path(".test_card_import_tmp")
        if tmp_path.exists():
            shutil.rmtree(tmp_path)
        tmp_path.mkdir()
        stats_path = tmp_path / "card_stats.csv"
        stats_path.write_text(text, encoding=encoding)
        self.addCleanup(lambda: shutil.rmtree(tmp_path, ignore_errors=True))
        return stats_path

    def test_import_card_data_normalizes_names(self):
        """Card import names should normalize case, punctuation, and spacing."""
        from card_data_importer import normalize_card_name

        self.assertEqual(normalize_card_name("  Llanowar   Elves  "), "llanowar elves")
        self.assertEqual(normalize_card_name("Chandra's Pyreling"), "chandra s pyreling")
        self.assertEqual(normalize_card_name("Cafe Familiar"), "cafe familiar")
        self.assertEqual(normalize_card_name(None), "")

    def test_import_card_data_loads_utf8_bom_csv_and_allows_blank_color(self):
        """17Lands CSV loading should tolerate a UTF-8 BOM and blank Color values."""
        from card_data_importer import load_card_stats

        stats_path = self._write_card_stats_fixture(
            "Name,Color,Rarity,# GIH,GIH WR\nNo Color Card,,common,1200,55.4%\n",
            encoding="utf-8-sig",
        )

        rows = load_card_stats(stats_path)

        self.assertEqual(rows[0]["Name"], "No Color Card")
        self.assertIsNone(rows[0]["Color"])
        self.assertEqual(rows[0]["# GIH"], 1200)
        self.assertEqual(rows[0]["GIH WR"], 55.4)

    def test_import_card_data_parses_integer_fields(self):
        """Count columns should parse as integers, including comma separators."""
        from card_data_importer import parse_card_stat_row

        row = parse_card_stat_row({
            "Name": "Count Card",
            "# Seen": "1,234",
            "# Picked": "567",
            "# GP": "456",
            "# OH": "345",
            "# GD": "234",
            "# GIH": "123",
            "# GNS": "12",
        })

        self.assertEqual(row["# Seen"], 1234)
        self.assertEqual(row["# Picked"], 567)
        self.assertEqual(row["# GP"], 456)
        self.assertEqual(row["# OH"], 345)
        self.assertEqual(row["# GD"], 234)
        self.assertEqual(row["# GIH"], 123)
        self.assertEqual(row["# GNS"], 12)

    def test_import_card_data_parses_percentages_decimals_and_pp(self):
        """Percent, decimal, and point-value fields should become floats."""
        from card_data_importer import parse_card_stat_row

        row = parse_card_stat_row({
            "Name": "Metric Card",
            "ALSA": "2.45",
            "ATA": "3.70",
            "% GP": "61.2%",
            "GP WR": "50.1%",
            "OH WR": "49.2%",
            "GD WR": "52.3%",
            "GIH WR": "62.6%",
            "GNS WR": "48.4%",
            "IIH": "14.8pp",
        })

        self.assertEqual(row["ALSA"], 2.45)
        self.assertEqual(row["ATA"], 3.70)
        self.assertEqual(row["% GP"], 61.2)
        self.assertEqual(row["GP WR"], 50.1)
        self.assertEqual(row["OH WR"], 49.2)
        self.assertEqual(row["GD WR"], 52.3)
        self.assertEqual(row["GIH WR"], 62.6)
        self.assertEqual(row["GNS WR"], 48.4)
        self.assertEqual(row["IIH"], 14.8)

    def test_import_card_data_treats_blank_values_as_none(self):
        """Blank metric cells should not crash parsing and should become None."""
        from card_data_importer import parse_card_stat_row

        row = parse_card_stat_row({
            "Name": "Blank Metrics",
            "# Seen": "",
            "ALSA": " ",
            "GIH WR": "",
            "IIH": None,
        })

        self.assertIsNone(row["# Seen"])
        self.assertIsNone(row["ALSA"])
        self.assertIsNone(row["GIH WR"])
        self.assertIsNone(row["IIH"])

    def test_import_card_data_summary_counts(self):
        """Summary counts should report total rows, present GIH WR, missing GIH WR, and sample size."""
        from card_data_importer import build_card_stats_summary

        rows = [
            {"Name": "A", "# GIH": 1200, "GIH WR": 61.0},
            {"Name": "B", "# GIH": 999, "GIH WR": 62.0},
            {"Name": "C", "# GIH": 1500, "GIH WR": None},
            {"Name": "D", "# GIH": None, "GIH WR": 55.0},
        ]

        summary = build_card_stats_summary(rows)

        self.assertEqual(summary["total_rows"], 4)
        self.assertEqual(summary["rows_with_gih_wr"], 3)
        self.assertEqual(summary["rows_missing_gih_wr"], 1)
        self.assertEqual(summary["rows_with_min_gih"], 1)

    def test_import_card_data_top_bottom_filter_by_gih_sample_size(self):
        """Top and bottom rankings should use GIH WR only after applying # GIH filtering."""
        from card_data_importer import build_card_stats_summary

        rows = [
            {"Name": "Low Sample Bomb", "# GIH": 10, "GIH WR": 99.0},
            {"Name": "Best Eligible", "# GIH": 1000, "GIH WR": 70.0},
            {"Name": "Middle Eligible", "# GIH": 2000, "GIH WR": 55.0},
            {"Name": "Worst Eligible", "# GIH": 1500, "GIH WR": 45.0},
        ]

        summary = build_card_stats_summary(rows, min_gih=1000, limit=2)

        self.assertEqual([row["Name"] for row in summary["top_cards"]], ["Best Eligible", "Middle Eligible"])
        self.assertEqual([row["Name"] for row in summary["bottom_cards"]], ["Worst Eligible", "Middle Eligible"])

    def test_import_card_data_summary_output(self):
        """Human-readable summary should include counts and ranked sections."""
        from card_data_importer import build_card_stats_summary, print_card_stats_summary

        rows = [
            {"Name": "Best Eligible", "# GIH": 1200, "GIH WR": 70.0},
            {"Name": "Worst Eligible", "# GIH": 1300, "GIH WR": 45.0},
            {"Name": "Missing", "# GIH": 1500, "GIH WR": None},
        ]
        summary = build_card_stats_summary(rows, limit=10)
        output = self._capture_output(print_card_stats_summary, summary)

        self.assertIn("Loaded 3 card stat rows", output)
        self.assertIn("Rows with GIH WR: 2", output)
        self.assertIn("Rows missing GIH WR: 1", output)
        self.assertIn("Rows with # GIH >= 1000: 2", output)
        self.assertIn("Top cards by GIH WR (# GIH >= 1000):", output)
        self.assertIn("1. Best Eligible - 70.0% GIH WR over 1200 GIH", output)
        self.assertIn("Bottom cards by GIH WR (# GIH >= 1000):", output)
        self.assertIn("1. Worst Eligible - 45.0% GIH WR over 1300 GIH", output)

    def _combined_stats_row(self, name, gih_wr=57.1, gih=1200):
        from card_data_importer import normalize_card_name

        return {
            "Name": name,
            "normalized_name": normalize_card_name(name),
            "ALSA": 2.85,
            "ATA": 3.70,
            "# GP": 1500,
            "GP WR": 51.2,
            "# OH": 700,
            "OH WR": 50.1,
            "# GIH": gih,
            "GIH WR": gih_wr,
            "# GNS": 300,
            "GNS WR": 48.4,
            "IIH": 5.5,
        }

    def _combined_metadata_row(self, name, display_cost="1R", type_line="Instant"):
        from card_data_importer import normalize_card_name

        return {
            "name": name,
            "normalized_name": normalize_card_name(name),
            "mana_cost": "{1}{R}" if display_cost == "1R" else "",
            "display_cost": display_cost,
            "mana_value": 2.0,
            "colors": ["R"],
            "color_identity": ["R"],
            "type_line": type_line,
            "oracle_text": "Test text.",
            "rarity": "common",
            "set": "msh",
            "collector_number": "101",
            "layout": "normal",
            "is_land": "Land" in type_line,
            "is_creature": "Creature" in type_line,
            "is_instant": "Instant" in type_line,
            "is_sorcery": "Sorcery" in type_line,
            "is_artifact": "Artifact" in type_line,
            "is_enchantment": "Enchantment" in type_line,
            "is_spell": "Land" not in type_line,
        }

    def test_combined_card_data_matches_by_normalized_name(self):
        """Stats and metadata should join even when source casing differs."""
        from card_data_importer import join_card_data

        stats_rows = [self._combined_stats_row("Repulsor Blast")]
        metadata_rows = [self._combined_metadata_row("repulsor blast")]

        joined = join_card_data(stats_rows, metadata_rows)

        self.assertEqual(joined["summary"]["matched_cards"], 1)
        self.assertEqual(joined["combined_cards"][0]["normalized_name"], "repulsor blast")

    def test_combined_card_data_flattens_metadata_and_stats(self):
        """Combined records should include app-friendly metadata and selected 17Lands stats."""
        from card_data_importer import join_card_data

        joined = join_card_data(
            [self._combined_stats_row("Repulsor Blast")],
            [self._combined_metadata_row("Repulsor Blast")],
        )
        card = joined["combined_cards"][0]

        self.assertEqual(card["name"], "Repulsor Blast")
        self.assertEqual(card["display_cost"], "1R")
        self.assertEqual(card["type_line"], "Instant")
        self.assertEqual(card["GIH WR"], 57.1)
        self.assertEqual(card["# GIH"], 1200)
        self.assertEqual(card["OH WR"], 50.1)
        self.assertEqual(card["IIH"], 5.5)
        self.assertNotIn("metadata", card)
        self.assertNotIn("stats", card)

    def test_combined_card_data_reports_unmatched_stats_rows(self):
        """Stats rows without matching processed metadata should be reported without crashing."""
        from card_data_importer import join_card_data

        joined = join_card_data(
            [self._combined_stats_row("Repulsor Blast"), self._combined_stats_row("Stats Only")],
            [self._combined_metadata_row("Repulsor Blast")],
        )

        self.assertEqual(joined["summary"]["matched_cards"], 1)
        self.assertEqual(joined["summary"]["unmatched_stats_rows"], 1)
        self.assertEqual(joined["summary"]["unmatched_stats_names"], ["stats only"])

    def test_combined_card_data_reports_unmatched_metadata_rows(self):
        """Metadata rows without matching stats should be reported without crashing."""
        from card_data_importer import join_card_data

        joined = join_card_data(
            [self._combined_stats_row("Repulsor Blast")],
            [self._combined_metadata_row("Repulsor Blast"), self._combined_metadata_row("Metadata Only")],
        )

        self.assertEqual(joined["summary"]["matched_cards"], 1)
        self.assertEqual(joined["summary"]["unmatched_metadata_rows"], 1)
        self.assertEqual(joined["summary"]["unmatched_metadata_names"], ["metadata only"])

    def test_combined_card_data_handles_duplicate_metadata_names_safely(self):
        """Duplicate metadata names should choose the first stable record and report the duplicate."""
        from card_data_importer import join_card_data

        first = self._combined_metadata_row("Repulsor Blast", display_cost="1R")
        duplicate = self._combined_metadata_row("repulsor blast", display_cost="2R", type_line="Sorcery")

        joined = join_card_data([self._combined_stats_row("Repulsor Blast")], [first, duplicate])
        card = joined["combined_cards"][0]

        self.assertEqual(card["display_cost"], "1R")
        self.assertEqual(card["type_line"], "Instant")
        self.assertEqual(joined["summary"]["duplicate_metadata_names"], 1)
        self.assertEqual(joined["summary"]["duplicate_metadata_normalized_names"], ["repulsor blast"])

    def test_combined_card_data_matches_transform_face_names(self):
        """Stats rows named for a card face should match parent Scryfall metadata."""
        from card_data_importer import join_card_data

        faces = [
            {
                "name": "Jennifer Walters",
                "mana_cost": "{3}{G}",
                "type_line": "Legendary Creature - Human Hero",
                "oracle_text": "Front text.",
            },
            {
                "name": "The Sensational She-Hulk",
                "type_line": "Legendary Creature - Human Hero",
                "oracle_text": "Back text.",
            },
        ]
        metadata = self._combined_metadata_row("Jennifer Walters // The Sensational She-Hulk", display_cost="3G", type_line="Legendary Creature - Human Hero")
        metadata["card_faces"] = faces
        metadata["layout"] = "transform"

        joined = join_card_data([self._combined_stats_row("Jennifer Walters", gih_wr=65.1, gih=2003)], [metadata])
        card = joined["combined_cards"][0]

        self.assertEqual(joined["summary"]["matched_cards"], 1)
        self.assertEqual(card["name"], "Jennifer Walters")
        self.assertEqual(card["parent_name"], "Jennifer Walters // The Sensational She-Hulk")
        self.assertEqual(card["matched_face_name"], "Jennifer Walters")
        self.assertEqual(card["card_faces"], faces)
        self.assertEqual(card["GIH WR"], 65.1)

    def test_combined_card_data_audit_lookup_reports_face_match(self):
        """Audit diagnostics should show when a requested name matched by card face."""
        from card_data_importer import AUDIT_LOOKUP_NAMES, build_combined_data_audit, join_card_data

        original_names = list(AUDIT_LOOKUP_NAMES)
        try:
            AUDIT_LOOKUP_NAMES[:] = ["Jennifer Walters"]
            faces = [{"name": "Jennifer Walters", "type_line": "Legendary Creature - Human Hero"}]
            metadata = self._combined_metadata_row("Jennifer Walters // The Sensational She-Hulk", type_line="Legendary Creature - Human Hero")
            metadata["card_faces"] = faces
            joined = join_card_data([self._combined_stats_row("Jennifer Walters")], [metadata])
            audit = build_combined_data_audit([self._combined_stats_row("Jennifer Walters")], [metadata], joined)
        finally:
            AUDIT_LOOKUP_NAMES[:] = original_names

        item = audit["lookup_diagnostics"][0]
        self.assertTrue(item["has_stats"])
        self.assertTrue(item["has_metadata"])
        self.assertTrue(item["is_combined"])
        self.assertEqual(item["parent_name"], "Jennifer Walters // The Sensational She-Hulk")
        self.assertEqual(item["matched_face_name"], "Jennifer Walters")
    def test_combined_card_data_writes_output_to_provided_path(self):
        """Combine helper should write combined_cards JSON to the caller-provided path."""
        import json
        import shutil
        from pathlib import Path
        from card_data_importer import combine_card_data

        tmp_path = Path(".test_combined_cards_tmp")
        if tmp_path.exists():
            shutil.rmtree(tmp_path)
        tmp_path.mkdir()
        self.addCleanup(lambda: shutil.rmtree(tmp_path, ignore_errors=True))
        stats_path = tmp_path / "card_stats.csv"
        metadata_path = tmp_path / "processed_cards.json"
        output_path = tmp_path / "combined_cards.json"

        stats_path.write_text("Name,ALSA,ATA,# GP,GP WR,# OH,OH WR,# GIH,GIH WR,# GNS,GNS WR,IIH\nRepulsor Blast,2.85,3.70,1500,51.2%,700,50.1%,1200,57.1%,300,48.4%,5.5pp\n", encoding="utf-8")
        metadata_path.write_text(json.dumps([self._combined_metadata_row("Repulsor Blast")]), encoding="utf-8")

        result = combine_card_data(stats_path=stats_path, metadata_path=metadata_path, output_path=output_path, print_summary=False)
        written = json.loads(output_path.read_text(encoding="utf-8"))

        self.assertEqual(result["summary"]["matched_cards"], 1)
        self.assertEqual(written[0]["name"], "Repulsor Blast")
        self.assertEqual(written[0]["GIH WR"], 57.1)

    def test_combined_card_data_top_preview_filters_by_gih_sample_size(self):
        """Top preview should rank by GIH WR after applying # GIH >= 1000."""
        from card_data_importer import build_top_combined_cards_preview, join_card_data

        stats_rows = [
            self._combined_stats_row("Low Sample Bomb", gih_wr=99.0, gih=10),
            self._combined_stats_row("Best Eligible", gih_wr=70.0, gih=1000),
            self._combined_stats_row("Second Eligible", gih_wr=60.0, gih=1500),
        ]
        metadata_rows = [
            self._combined_metadata_row("Low Sample Bomb"),
            self._combined_metadata_row("Best Eligible"),
            self._combined_metadata_row("Second Eligible"),
        ]
        joined = join_card_data(stats_rows, metadata_rows)
        preview = build_top_combined_cards_preview(joined["combined_cards"], min_gih=1000, limit=10)

        self.assertEqual([card["name"] for card in preview], ["Best Eligible", "Second Eligible"])

    def test_lookup_card_prints_selected_combined_fields(self):
        """Lookup should print the user-facing fields from combined card data."""
        import json
        import shutil
        from pathlib import Path
        from card_data_importer import lookup_card

        tmp_path = Path(".test_lookup_card_tmp")
        if tmp_path.exists():
            shutil.rmtree(tmp_path)
        tmp_path.mkdir()
        self.addCleanup(lambda: shutil.rmtree(tmp_path, ignore_errors=True))
        combined_path = tmp_path / "combined_cards.json"
        combined_path.write_text(json.dumps([
            {
                "name": "Jennifer Walters",
                "normalized_name": "jennifer walters",
                "display_cost": "1W",
                "mana_value": 2.0,
                "type_line": "Legendary Creature - Human Advisor Hero",
                "colors": ["W"],
                "rarity": "rare",
                "GIH WR": 65.1,
                "# GIH": 2003,
                "OH WR": 62.2,
                "IIH": 8.4,
                "oracle_text": "Test oracle text.",
            }
        ]), encoding="utf-8")

        output = self._capture_output(lookup_card, "jennifer walters", combined_path)

        self.assertIn("name: Jennifer Walters", output)
        self.assertIn("display_cost: 1W", output)
        self.assertIn("mana_value: 2.0", output)
        self.assertIn("type_line: Legendary Creature - Human Advisor Hero", output)
        self.assertIn("colors: W", output)
        self.assertIn("rarity: rare", output)
        self.assertIn("GIH WR: 65.1", output)
        self.assertIn("# GIH: 2003", output)
        self.assertIn("OH WR: 62.2", output)
        self.assertIn("IIH: 8.4", output)
        self.assertIn("oracle_text: Test oracle text.", output)

    def _role_card(self, oracle_text="", type_line="Instant", is_creature=False, is_artifact=False, name="Role Card", mana_value=2):
        return {
            "name": name,
            "normalized_name": name.casefold(),
            "type_line": type_line,
            "oracle_text": oracle_text,
            "is_creature": is_creature,
            "is_artifact": is_artifact,
            "display_cost": "1G",
            "mana_value": mana_value,
            "colors": ["G"],
            "rarity": "common",
        }

    def test_role_tags_detect_basic_landcycling(self):
        from card_data_importer import detect_role_tags

        tags = detect_role_tags(self._role_card("Basic landcycling {2}"))

        self.assertIn("basic_landcycler", tags)

    def test_role_tags_basic_landcycling_has_tutor_and_details(self):
        from card_data_importer import tag_card_roles

        tagged = tag_card_roles([self._role_card("Basic landcycling {2} ({2}, Discard this card: Search your library for a basic land card.)")])[0]

        self.assertIn("basic_landcycler", tagged["role_tags"])
        self.assertIn("tutor_land", tagged["role_tags"])
        self.assertEqual(tagged["role_details"]["basic_landcycling"]["cost"], 2)
        self.assertEqual(tagged["role_details"]["basic_landcycling"]["target"], "basic land")
        self.assertTrue(tagged["role_details"]["basic_landcycling"]["requires_mana_before_helping"])
        self.assertEqual(tagged["opening_hand_relevance"], "mana_access")

    def test_role_tags_opening_hand_relevance_direct(self):
        from card_data_importer import tag_card_roles

        tagged = tag_card_roles([self._role_card("If this card is in your opening hand, you may reveal it.")])[0]

        self.assertEqual(tagged["opening_hand_relevance"], "direct")

    def test_role_tags_opening_hand_relevance_smoothing(self):
        from card_data_importer import tag_card_roles

        draw_card = tag_card_roles([self._role_card("Draw a card.")])[0]
        connive_card = tag_card_roles([self._role_card("Target creature connives.")])[0]
        scry_card = tag_card_roles([self._role_card("Scry 2.")])[0]

        self.assertEqual(draw_card["opening_hand_relevance"], "smoothing")
        self.assertEqual(connive_card["opening_hand_relevance"], "smoothing")
        self.assertEqual(scry_card["opening_hand_relevance"], "smoothing")

    def test_role_tags_mana_and_conditional_details(self):
        from card_data_importer import tag_card_roles

        mana_card = tag_card_roles([self._role_card("{T}: Add {G}.", type_line="Creature - Elf", is_creature=True)])[0]
        conditional_card = tag_card_roles([self._role_card("{T}: Add {R}. Spend this mana only to cast artifact spells.")])[0]

        self.assertEqual(mana_card["role_details"]["mana_ability"]["raw_text"], "{T}: Add {G}.")
        self.assertEqual(mana_card["role_details"]["mana_ability"]["scope"], "color_specific")
        self.assertTrue(mana_card["role_details"]["mana_ability"]["early_mana_access"])
        self.assertEqual(conditional_card["role_details"]["conditional_mana"]["raw_text"], "{T}: Add {R}. Spend this mana only to cast artifact spells.")

    def test_role_tags_universal_mana_source_is_early_mana_access(self):
        from card_data_importer import tag_card_roles

        tagged = tag_card_roles([self._role_card("{T}: Add one mana of any color.", type_line="Creature - Alien Spy", is_creature=True, name="Undercover Skrull")])[0]

        mana_ability = tagged["role_details"]["mana_ability"]
        self.assertEqual(mana_ability["scope"], "universal_any_color")
        self.assertTrue(mana_ability["early_mana_access"])
        self.assertEqual(tagged["opening_hand_relevance"], "mana_access")

    def test_role_tags_artifact_only_mana_is_context(self):
        from card_data_importer import tag_card_roles

        tagged = tag_card_roles([self._role_card("{T}: Add {U}. This mana can't be spent to cast a nonartifact spell.", type_line="Artifact Creature - Robot", is_creature=True, is_artifact=True, name="Hydraulic Helper")])[0]

        mana_ability = tagged["role_details"]["mana_ability"]
        self.assertEqual(mana_ability["scope"], "artifact_only")
        self.assertFalse(mana_ability["early_mana_access"])
        self.assertEqual(tagged["opening_hand_relevance"], "context")

    def test_role_tags_creature_ability_only_mana_is_context(self):
        from card_data_importer import tag_card_roles

        tagged = tag_card_roles([self._role_card("{T}: Add two mana of any one color. Spend this mana only to activate abilities of creature sources.", type_line="Legendary Creature - Human Hero", is_creature=True, name="Shang-Chi, Master of Kung Fu")])[0]

        mana_ability = tagged["role_details"]["mana_ability"]
        self.assertEqual(mana_ability["scope"], "creature_ability_only")
        self.assertFalse(mana_ability["early_mana_access"])
        self.assertEqual(tagged["opening_hand_relevance"], "context")

    def test_role_tags_expensive_variable_mana_is_not_early_mana_access(self):
        from card_data_importer import tag_card_roles

        tagged = tag_card_roles([self._role_card("{T}: Add X mana of any one color, where X is Doc Samson's power.", type_line="Legendary Creature - Human Hero", is_creature=True, name="Doc Samson, Super Psychiatrist", mana_value=5)])[0]

        mana_ability = tagged["role_details"]["mana_ability"]
        self.assertEqual(mana_ability["scope"], "universal_variable")
        self.assertFalse(mana_ability["early_mana_access"])
        self.assertEqual(tagged["opening_hand_relevance"], "context")

    def test_role_tags_creature_mana_source_timing_is_summoning_sick(self):
        from card_data_importer import tag_card_roles

        tagged = tag_card_roles([self._role_card("{T}: Add {W}.", type_line="Creature - Human", is_creature=True)])[0]

        self.assertEqual(tagged["role_details"]["mana_ability"]["timing"], "summoning_sick_creature")

    def test_role_tags_noncreature_artifact_timing_is_immediate(self):
        from card_data_importer import tag_card_roles

        tagged = tag_card_roles([self._role_card("{T}: Add {W}.", type_line="Artifact", is_artifact=True, mana_value=2)])[0]

        self.assertEqual(tagged["role_details"]["mana_ability"]["timing"], "immediate_noncreature_artifact")

    def test_role_tags_enters_tapped_artifact_timing(self):
        from card_data_importer import tag_card_roles

        tagged = tag_card_roles([self._role_card("This artifact enters tapped.\n{T}: Add {C}.", type_line="Artifact", is_artifact=True, mana_value=2)])[0]

        mana_ability = tagged["role_details"]["mana_ability"]
        self.assertEqual(mana_ability["timing"], "enters_tapped")
        self.assertEqual(mana_ability["scope"], "colorless_only")
        self.assertFalse(mana_ability["early_mana_access"])

    def test_role_tags_colorless_mana_scope(self):
        from card_data_importer import tag_card_roles

        tagged = tag_card_roles([self._role_card("{T}: Add {C}{C}{C}.", type_line="Artifact", is_artifact=True)])[0]

        mana_ability = tagged["role_details"]["mana_ability"]
        self.assertEqual(mana_ability["scope"], "colorless_only")
        self.assertEqual(mana_ability["produces"], ["C", "C", "C"])

    def test_role_tags_single_color_mana_scope_and_produces(self):
        from card_data_importer import tag_card_roles

        tagged = tag_card_roles([self._role_card("{T}: Add {W}.", type_line="Artifact", is_artifact=True)])[0]

        mana_ability = tagged["role_details"]["mana_ability"]
        self.assertEqual(mana_ability["scope"], "color_specific")
        self.assertEqual(mana_ability["produces"], ["W"])

    def test_role_tags_artifact_creature_mana_source_is_not_mana_rock(self):
        from card_data_importer import detect_role_tags

        tags = detect_role_tags(self._role_card("{T}: Add {U}.", type_line="Artifact Creature - Robot", is_creature=True, is_artifact=True))

        self.assertIn("mana_dork", tags)
        self.assertNotIn("mana_rock", tags)

    def test_role_tags_mind_stone_style_artifact_is_early_mana_access(self):
        from card_data_importer import tag_card_roles

        tagged = tag_card_roles([self._role_card("{T}: Add {W}.", type_line="Artifact", is_artifact=True, name="The Mind Stone", mana_value=2)])[0]

        mana_ability = tagged["role_details"]["mana_ability"]
        self.assertEqual(mana_ability["scope"], "color_specific")
        self.assertEqual(mana_ability["timing"], "immediate_noncreature_artifact")
        self.assertTrue(mana_ability["early_mana_access"])
        self.assertEqual(tagged["opening_hand_relevance"], "mana_access")

    def test_role_tags_detect_mana_dork(self):
        from card_data_importer import detect_role_tags

        tags = detect_role_tags(self._role_card("{T}: Add {G}.", type_line="Creature - Elf", is_creature=True))

        self.assertIn("mana_dork", tags)

    def test_role_tags_detect_mana_rock(self):
        from card_data_importer import detect_role_tags

        tags = detect_role_tags(self._role_card("{T}: Add {C}.", type_line="Artifact", is_artifact=True))

        self.assertIn("mana_rock", tags)

    def test_role_tags_detect_conditional_mana_source(self):
        from card_data_importer import detect_role_tags

        tags = detect_role_tags(self._role_card("{T}: Add {R}. Spend this mana only to cast artifact spells."))

        self.assertIn("conditional_mana_source", tags)

    def test_role_tags_detect_treasure_maker(self):
        from card_data_importer import detect_role_tags

        tags = detect_role_tags(self._role_card("Create a Treasure token."))

        self.assertIn("treasure_maker", tags)

    def test_role_tags_detect_card_draw(self):
        from card_data_importer import detect_role_tags

        tags = detect_role_tags(self._role_card("Draw two cards."))

        self.assertIn("card_draw", tags)
    def test_role_tags_bruce_banner_draw_x_cards_is_smoothing(self):
        from card_data_importer import tag_card_roles

        tagged = tag_card_roles([self._role_card("{X}{X}, {T}: Draw X cards. Activate only as a sorcery.", type_line="Legendary Creature - Human Scientist Hero", is_creature=True, name="Bruce Banner", mana_value=1)])[0]

        self.assertIn("card_draw", tagged["role_tags"])
        self.assertEqual(tagged["opening_hand_relevance"], "smoothing")

    def test_role_tags_bruce_banner_smoothing_details(self):
        from card_data_importer import tag_card_roles

        tagged = tag_card_roles([self._role_card("{X}{X}, {T}: Draw X cards. Activate only as a sorcery.", type_line="Legendary Creature - Human Scientist Hero", is_creature=True, name="Bruce Banner", mana_value=1)])[0]
        smoothing = tagged["role_details"]["smoothing"]

        self.assertEqual(smoothing["kind"], "activated_draw_engine")
        self.assertTrue(smoothing["requires_tap"])
        self.assertTrue(smoothing["requires_surviving"])
        self.assertEqual(smoothing["earliest_relevant_turn"], 2)

    def test_role_tags_hex_magic_hand_reload_is_smoothing(self):
        from card_data_importer import tag_card_roles

        tagged = tag_card_roles([self._role_card("Exile all the cards from your hand, then draw that many cards plus one.", type_line="Sorcery", name="Hex Magic", mana_value=3)])[0]

        self.assertIn("card_draw", tagged["role_tags"])
        self.assertIn("hand_reload", tagged["role_tags"])
        self.assertEqual(tagged["opening_hand_relevance"], "smoothing")

    def test_role_tags_hex_magic_smoothing_details(self):
        from card_data_importer import tag_card_roles

        tagged = tag_card_roles([self._role_card("Exile all the cards from your hand, then draw that many cards plus one.", type_line="Sorcery", name="Hex Magic", mana_value=3)])[0]
        smoothing = tagged["role_details"]["smoothing"]

        self.assertEqual(smoothing["kind"], "hand_reload")
        self.assertEqual(smoothing["timing"], "turn_3_plus")
        self.assertEqual(smoothing["requires_mana"], 3)
        self.assertTrue(smoothing["better_with_more_cards_in_hand"])

    def test_role_tags_second_draw_payoff_is_not_card_draw(self):
        from card_data_importer import detect_role_tags

        tags = detect_role_tags(self._role_card("Whenever you draw your second card each turn, put a +1/+1 counter on this creature."))

        self.assertNotIn("card_draw", tags)

    def test_role_tags_detect_connive_rummage_or_loot(self):
        from card_data_importer import detect_role_tags

        connive_tags = detect_role_tags(self._role_card("Target creature connives."))
        rummage_tags = detect_role_tags(self._role_card("Discard a card, then draw a card."))

        self.assertIn("rummage_or_loot", connive_tags)
        self.assertIn("rummage_or_loot", rummage_tags)

    def test_role_tags_detect_scry_or_surveil(self):
        from card_data_importer import detect_role_tags

        scry_tags = detect_role_tags(self._role_card("Scry 2."))
        surveil_tags = detect_role_tags(self._role_card("Surveil 1."))

        self.assertIn("surveil_or_scry", scry_tags)
        self.assertIn("surveil_or_scry", surveil_tags)

    def test_role_tags_detect_land_tutor_and_ramp(self):
        from card_data_importer import detect_role_tags

        tutor_tags = detect_role_tags(self._role_card("Search your library for a basic land card, reveal it, put it into your hand."))
        ramp_tags = detect_role_tags(self._role_card("You may put a land card from your hand onto the battlefield."))

        self.assertIn("tutor_land", tutor_tags)
        self.assertIn("extra_land_or_ramp", ramp_tags)

    def test_role_tags_detect_opening_hand_special(self):
        from card_data_importer import detect_role_tags

        tags = detect_role_tags(self._role_card("If this card is in your opening hand, you may reveal it."))

        self.assertIn("opening_hand_special", tags)

    def test_role_tags_write_tagged_output(self):
        import json
        import shutil
        from pathlib import Path
        from card_data_importer import tag_card_roles_file

        tmp_path = Path(".test_tagged_cards_tmp")
        if tmp_path.exists():
            shutil.rmtree(tmp_path)
        tmp_path.mkdir()
        self.addCleanup(lambda: shutil.rmtree(tmp_path, ignore_errors=True))
        input_path = tmp_path / "combined_cards.json"
        output_path = tmp_path / "tagged_cards.json"
        input_path.write_text(json.dumps([
            self._role_card("Basic landcycling {2}", name="Cycler"),
            self._role_card("{T}: Add {G}.", type_line="Creature - Elf", is_creature=True, name="Dork"),
        ]), encoding="utf-8")

        result = tag_card_roles_file(input_path=input_path, output_path=output_path, print_summary=False)
        written = json.loads(output_path.read_text(encoding="utf-8"))

        self.assertEqual(result["summary"]["loaded_cards"], 2)
        self.assertIn("basic_landcycler", written[0]["role_tags"])
        self.assertEqual(written[0]["role_details"]["basic_landcycling"]["cost"], 2)
        self.assertEqual(written[0]["opening_hand_relevance"], "mana_access")
        self.assertIn("mana_dork", written[1]["role_tags"])
        self.assertEqual(written[1]["role_details"]["mana_ability"]["raw_text"], "{T}: Add {G}.")
        self.assertEqual(written[1]["role_details"]["mana_ability"]["scope"], "color_specific")
        self.assertTrue(written[1]["role_details"]["mana_ability"]["early_mana_access"])

    def test_lookup_card_shows_role_tags_when_present(self):
        import json
        import shutil
        from pathlib import Path
        from card_data_importer import lookup_card

        tmp_path = Path(".test_lookup_tagged_tmp")
        if tmp_path.exists():
            shutil.rmtree(tmp_path)
        tmp_path.mkdir()
        self.addCleanup(lambda: shutil.rmtree(tmp_path, ignore_errors=True))
        tagged_path = tmp_path / "tagged_cards.json"
        tagged_path.write_text(json.dumps([
            {
                "name": "Arc Reactor",
                "normalized_name": "arc reactor",
                "display_cost": "2",
                "mana_value": 2,
                "type_line": "Artifact",
                "colors": [],
                "rarity": "rare",
                "GIH WR": 55.0,
                "# GIH": 1200,
                "OH WR": 54.0,
                "IIH": 3.0,
                "oracle_text": "{T}: Add {C}.",
                "role_tags": ["mana_rock"],
                "role_details": {"mana_ability": {"raw_text": "{T}: Add {C}.", "scope": "colorless_only", "timing": "immediate_noncreature_artifact", "early_mana_access": False, "produces": ["C"]}},
                "opening_hand_relevance": "context",
            }
        ]), encoding="utf-8")

        output = self._capture_output(lookup_card, "Arc Reactor", tagged_path)

        self.assertIn("role_tags: mana_rock", output)
        self.assertIn("role_details: {\"mana_ability\": {\"early_mana_access\": false, \"produces\": [\"C\"], \"raw_text\": \"{T}: Add {C}.\", \"scope\": \"colorless_only\", \"timing\": \"immediate_noncreature_artifact\"}}", output)
        self.assertIn("opening_hand_relevance: context", output)

    def _tagged_csv_fixture(self):
        return [
            {
                "name": "Savage Land Dinosaur",
                "display_cost": "4GG",
                "mana_value": 6,
                "type_line": "Creature - Dinosaur",
                "rarity": "common",
                "GIH WR": 54.9,
                "# GIH": 13236,
                "OH WR": 52.9,
                "IIH": -0.5,
                "opening_hand_relevance": "mana_access",
                "role_tags": ["basic_landcycler", "tutor_land"],
                "role_details": {"basic_landcycling": {"cost": 2}},
            },
            {
                "name": "Plain Creature",
                "display_cost": "2G",
                "mana_value": 3,
                "type_line": "Creature",
                "rarity": "common",
                "role_tags": [],
                "role_details": {},
            },
        ]

    def _write_tagged_csv_fixture(self, cards=None):
        import json
        import shutil
        from pathlib import Path

        tmp_path = Path(".test_tagged_csv_tmp")
        if tmp_path.exists():
            shutil.rmtree(tmp_path)
        tmp_path.mkdir()
        self.addCleanup(lambda: shutil.rmtree(tmp_path, ignore_errors=True))
        input_path = tmp_path / "tagged_cards.json"
        wide_path = tmp_path / "tagged_cards_wide.csv"
        by_tag_path = tmp_path / "tagged_cards_by_tag.csv"
        input_path.write_text(json.dumps(cards or self._tagged_csv_fixture()), encoding="utf-8")
        return input_path, wide_path, by_tag_path

    def test_export_tagged_csv_wide_writes_true_false_columns(self):
        import csv
        from card_data_importer import TAGGED_WIDE_CSV_COLUMNS, export_tagged_cards_csv

        input_path, wide_path, by_tag_path = self._write_tagged_csv_fixture()

        summary = export_tagged_cards_csv(input_path=input_path, wide_output_path=wide_path, by_tag_output_path=by_tag_path, print_summary=False)
        with open(wide_path, newline="", encoding="utf-8") as csv_file:
            rows = list(csv.DictReader(csv_file))

        self.assertEqual(summary["loaded_cards"], 2)
        self.assertEqual(rows[0].keys(), dict.fromkeys(TAGGED_WIDE_CSV_COLUMNS).keys())
        self.assertEqual(rows[0]["tag_basic_landcycler"], "TRUE")
        self.assertEqual(rows[0]["tag_tutor_land"], "TRUE")
        self.assertEqual(rows[0]["tag_mana_dork"], "FALSE")
        self.assertEqual(rows[1]["tag_basic_landcycler"], "FALSE")

    def test_export_tagged_csv_wide_basic_landcycling_cost(self):
        from card_data_importer import tagged_card_to_wide_csv_row

        with_cost = tagged_card_to_wide_csv_row(self._tagged_csv_fixture()[0])
        without_cost = tagged_card_to_wide_csv_row(self._tagged_csv_fixture()[1])

        self.assertEqual(with_cost["basic_landcycling_cost"], 2)
        self.assertEqual(without_cost["basic_landcycling_cost"], "")

    def test_export_tagged_csv_by_tag_writes_one_row_per_card_tag_pair(self):
        import csv
        from card_data_importer import TAGGED_BY_TAG_CSV_COLUMNS, export_tagged_cards_csv

        input_path, wide_path, by_tag_path = self._write_tagged_csv_fixture()

        summary = export_tagged_cards_csv(input_path=input_path, wide_output_path=wide_path, by_tag_output_path=by_tag_path, print_summary=False)
        with open(by_tag_path, newline="", encoding="utf-8") as csv_file:
            rows = list(csv.DictReader(csv_file))

        self.assertEqual(summary["by_tag_rows"], 2)
        self.assertEqual(rows[0].keys(), dict.fromkeys(TAGGED_BY_TAG_CSV_COLUMNS).keys())
        self.assertEqual([row["role_tag"] for row in rows], ["basic_landcycler", "tutor_land"])
        self.assertEqual([row["name"] for row in rows], ["Savage Land Dinosaur", "Savage Land Dinosaur"])
        self.assertEqual(rows[0]["basic_landcycling_cost"], "2")

    def test_export_tagged_csv_by_tag_omits_cards_with_no_tags(self):
        from card_data_importer import tagged_card_to_by_tag_csv_rows

        rows = tagged_card_to_by_tag_csv_rows(self._tagged_csv_fixture()[1])

        self.assertEqual(rows, [])
    def _role_audit_fixture(self):
        return [
            {
                "name": "Missing Detail Dork",
                "display_cost": "1G",
                "mana_value": 2,
                "type_line": "Creature - Elf",
                "oracle_text": "{T}: Add {G}.",
                "GIH WR": 55.0,
                "# GIH": 1500,
                "OH WR": 54.0,
                "IIH": 1.2,
                "role_tags": ["mana_dork"],
                "role_details": {},
                "opening_hand_relevance": "context",
            },
            {
                "name": "Strong Vanilla",
                "display_cost": "2R",
                "mana_value": 3,
                "type_line": "Creature - Hero",
                "oracle_text": "First strike.",
                "GIH WR": 61.0,
                "# GIH": 2200,
                "OH WR": 58.0,
                "IIH": 4.4,
                "role_tags": [],
                "role_details": {},
            },
            {
                "name": "Weak Cycler",
                "display_cost": "4G",
                "mana_value": 5,
                "type_line": "Creature - Dinosaur",
                "oracle_text": "Basic landcycling {2}.",
                "GIH WR": 49.5,
                "# GIH": 1700,
                "OH WR": 48.0,
                "IIH": -1.1,
                "role_tags": ["basic_landcycler", "tutor_land"],
                "role_details": {"basic_landcycling": {"cost": 2}},
                "opening_hand_relevance": "mana_access",
            },
            {
                "name": "Smooth Draw",
                "display_cost": "1U",
                "mana_value": 2,
                "type_line": "Instant",
                "oracle_text": "Draw a card.",
                "GIH WR": 53.0,
                "# GIH": 1300,
                "OH WR": 52.0,
                "IIH": 0.8,
                "role_tags": ["card_draw"],
                "role_details": {},
                "opening_hand_relevance": "smoothing",
            },
            {
                "name": "The Masters of Evil",
                "display_cost": "3B",
                "mana_value": 4,
                "type_line": "Enchantment",
                "oracle_text": "Search your library for a Plan card, reveal it, then shuffle.",
                "GIH WR": 52.0,
                "# GIH": 1100,
                "OH WR": 50.0,
                "IIH": 0.2,
                "role_tags": [],
                "role_details": {},
            },
            {
                "name": "Vision Quest",
                "display_cost": "2U",
                "mana_value": 3,
                "type_line": "Sorcery",
                "oracle_text": "Search your library for an artifact creature card, reveal it, then shuffle.",
                "GIH WR": 51.0,
                "# GIH": 1200,
                "OH WR": 49.0,
                "IIH": -0.1,
                "role_tags": [],
                "role_details": {},
            },
            {
                "name": "Unreviewed Search",
                "display_cost": "1G",
                "mana_value": 2,
                "type_line": "Sorcery",
                "oracle_text": "Search your library for a card, then shuffle.",
                "GIH WR": 52.0,
                "# GIH": 1000,
                "OH WR": 50.0,
                "IIH": 0.0,
                "role_tags": [],
                "role_details": {},
            },
        ]

    def _write_role_audit_fixture(self):
        import json
        import shutil
        from pathlib import Path

        tmp_path = Path(".test_role_audit_tmp")
        if tmp_path.exists():
            shutil.rmtree(tmp_path)
        tmp_path.mkdir()
        self.addCleanup(lambda: shutil.rmtree(tmp_path, ignore_errors=True))
        input_path = tmp_path / "tagged_cards.json"
        output_path = tmp_path / "role_audit_report.md"
        input_path.write_text(json.dumps(self._role_audit_fixture()), encoding="utf-8")
        return input_path, output_path

    def test_export_role_audit_creates_markdown_report(self):
        from card_data_importer import export_role_audit_report

        input_path, output_path = self._write_role_audit_fixture()

        summary = export_role_audit_report(input_path=input_path, output_path=output_path, print_summary=False)

        self.assertTrue(output_path.exists())
        self.assertEqual(summary["output_path"], str(output_path).replace("\\", "/"))
        self.assertIn("Early Mana Access", summary["sections"])

    def test_export_role_audit_suspicious_catches_missing_mana_ability(self):
        from card_data_importer import export_role_audit_report

        input_path, output_path = self._write_role_audit_fixture()
        export_role_audit_report(input_path=input_path, output_path=output_path, print_summary=False)
        report = output_path.read_text(encoding="utf-8")

        self.assertIn("## Suspicious / Needs Review", report)
        self.assertIn("Missing Detail Dork", report)
        self.assertIn("mana tag is present but role_details.mana_ability is missing", report)

    def test_export_role_audit_high_impact_untagged(self):
        from card_data_importer import export_role_audit_report

        input_path, output_path = self._write_role_audit_fixture()
        export_role_audit_report(input_path=input_path, output_path=output_path, print_summary=False)
        report = output_path.read_text(encoding="utf-8")

        self.assertIn("## High-Impact Untagged Cards", report)
        self.assertIn("Strong Vanilla", report)
        self.assertIn("GIH WR: 61.0", report)

    def test_export_role_audit_low_stat_tagged(self):
        from card_data_importer import export_role_audit_report

        input_path, output_path = self._write_role_audit_fixture()
        export_role_audit_report(input_path=input_path, output_path=output_path, print_summary=False)
        report = output_path.read_text(encoding="utf-8")

        self.assertIn("## Low-Stat Tagged Cards", report)
        self.assertIn("Weak Cycler", report)
        self.assertIn("GIH WR: 49.5", report)

    def test_export_role_audit_includes_oracle_text(self):
        from card_data_importer import export_role_audit_report

        input_path, output_path = self._write_role_audit_fixture()
        export_role_audit_report(input_path=input_path, output_path=output_path, print_summary=False)
        report = output_path.read_text(encoding="utf-8")

        self.assertIn("oracle_text:", report)
        self.assertIn("Draw a card.", report)
        self.assertIn("Basic landcycling {2}.", report)
    def test_role_audit_reviewed_context_cards_are_not_suspicious(self):
        from card_data_importer import build_role_audit_sections

        sections = build_role_audit_sections(self._role_audit_fixture())
        suspicious_names = {card["name"] for card in sections["Suspicious / Needs Review"]}

        self.assertNotIn("The Masters of Evil", suspicious_names)
        self.assertNotIn("Vision Quest", suspicious_names)

    def test_role_audit_reviewed_context_cards_have_future_tag_section(self):
        from card_data_importer import build_role_audit_sections

        sections = build_role_audit_sections(self._role_audit_fixture())
        future_cards = {card["name"]: card for card in sections["Known Context / Future Tags"]}

        self.assertIn("The Masters of Evil", future_cards)
        self.assertIn("Vision Quest", future_cards)
        self.assertIn("Plan tutor", future_cards["The Masters of Evil"]["known_context_note"])
        self.assertIn("Artifact-creature tutor", future_cards["Vision Quest"]["known_context_note"])

    def test_role_audit_reviewed_context_cards_do_not_gain_opening_relevance(self):
        from card_data_importer import build_role_audit_sections

        sections = build_role_audit_sections(self._role_audit_fixture())
        future_cards = {card["name"]: card for card in sections["Known Context / Future Tags"]}

        self.assertNotIn("opening_hand_relevance", future_cards["The Masters of Evil"])
        self.assertNotIn("opening_hand_relevance", future_cards["Vision Quest"])

    def test_role_audit_unreviewed_search_still_suspicious(self):
        from card_data_importer import build_role_audit_sections

        sections = build_role_audit_sections(self._role_audit_fixture())
        suspicious_names = {card["name"] for card in sections["Suspicious / Needs Review"]}

        self.assertIn("Unreviewed Search", suspicious_names)
    def test_role_audit_basic_landcycler_high_mana_access_is_not_suspicious(self):
        from card_data_importer import suspicious_role_audit_reasons

        card = {
            "name": "Expensive Cycler",
            "mana_value": 6,
            "oracle_text": "Basic landcycling {2}.",
            "role_tags": ["basic_landcycler", "tutor_land"],
            "role_details": {"basic_landcycling": {"cost": 2}},
            "opening_hand_relevance": "mana_access",
        }

        reasons = suspicious_role_audit_reasons(card)

        self.assertNotIn("mana_value is 4 or greater but opening_hand_relevance is mana_access", reasons)
        self.assertNotIn("opening_hand_relevance is mana_access without early mana or basic landcycling", reasons)

    def test_role_audit_saga_draw_step_reminder_is_not_missing_draw_tag(self):
        from card_data_importer import suspicious_role_audit_reasons

        card = {
            "name": "Saga Reminder",
            "oracle_text": "Read ahead. (As this Saga enters and after your draw step, add a lore counter.)",
            "role_tags": [],
            "role_details": {},
        }

        self.assertEqual(suspicious_role_audit_reasons(card), [])

    def test_role_audit_second_draw_payoff_is_not_missing_card_draw(self):
        from card_data_importer import suspicious_role_audit_reasons

        card = {
            "name": "Second Draw Payoff",
            "oracle_text": "Whenever you draw your second card each turn, put a +1/+1 counter on this creature.",
            "role_tags": [],
            "role_details": {},
        }

        self.assertEqual(suspicious_role_audit_reasons(card), [])

    def test_role_audit_real_untagged_draw_still_triggers_suspicion(self):
        from card_data_importer import suspicious_role_audit_reasons

        card = {
            "name": "Untagged Draw",
            "oracle_text": "Draw a card.",
            "role_tags": [],
            "role_details": {},
        }

        self.assertIn("no role_tags but oracle text contains a tag-like phrase", suspicious_role_audit_reasons(card))

    def test_role_audit_real_untagged_search_still_triggers_suspicion(self):
        from card_data_importer import suspicious_role_audit_reasons

        card = {
            "name": "Untagged Search",
            "oracle_text": "Search your library for a card, then shuffle.",
            "role_tags": [],
            "role_details": {},
        }

        self.assertIn("no role_tags but oracle text contains a tag-like phrase", suspicious_role_audit_reasons(card))

    def _sample_scryfall_page(self, data, has_more=False, next_page=None):
        page = {"object": "list", "data": data, "has_more": has_more}
        if next_page:
            page["next_page"] = next_page
        return page

    def test_scryfall_import_handles_pagination(self):
        """Scryfall fetch should follow has_more and next_page until complete."""
        from card_data_importer import fetch_scryfall_cards

        calls = []
        pages = {
            "first": self._sample_scryfall_page(
                [{"name": "First Card", "set": "msh"}],
                has_more=True,
                next_page="second",
            ),
            "second": self._sample_scryfall_page([{"name": "Second Card", "set": "msh"}]),
        }

        def fake_fetch(url):
            calls.append(url)
            return pages["first"] if len(calls) == 1 else pages[url]

        cards = fetch_scryfall_cards("msh", fetch_page=fake_fetch)

        self.assertEqual([card["name"] for card in cards], ["First Card", "Second Card"])
        self.assertEqual(len(calls), 2)
        self.assertIn("q=e%3Amsh", calls[0])
        self.assertEqual(calls[1], "second")

    def test_scryfall_import_preserves_key_metadata_fields(self):
        """Scryfall metadata simplification should keep the fields this project needs."""
        from card_data_importer import simplify_scryfall_card

        card = simplify_scryfall_card({
            "name": "Repulsor Blast",
            "mana_cost": "{1}{R}",
            "cmc": 2.0,
            "colors": ["R"],
            "color_identity": ["R"],
            "type_line": "Instant",
            "oracle_text": "Repulsor Blast deals 3 damage to any target.",
            "rarity": "common",
            "set": "msh",
            "collector_number": "101",
            "layout": "normal",
            "image_uris": {"normal": "ignored"},
        })

        self.assertEqual(card["name"], "Repulsor Blast")
        self.assertEqual(card["mana_cost"], "{1}{R}")
        self.assertEqual(card["cmc"], 2.0)
        self.assertEqual(card["colors"], ["R"])
        self.assertEqual(card["color_identity"], ["R"])
        self.assertEqual(card["type_line"], "Instant")
        self.assertEqual(card["oracle_text"], "Repulsor Blast deals 3 damage to any target.")
        self.assertEqual(card["rarity"], "common")
        self.assertEqual(card["set"], "msh")
        self.assertEqual(card["collector_number"], "101")
        self.assertEqual(card["layout"], "normal")
        self.assertNotIn("image_uris", card)

    def test_scryfall_import_preserves_card_faces(self):
        """Multi-face cards should keep card_faces intact for later metadata handling."""
        from card_data_importer import simplify_scryfall_card

        faces = [
            {"name": "Front", "mana_cost": "{W}", "oracle_text": "Front text."},
            {"name": "Back", "mana_cost": "", "oracle_text": "Back text."},
        ]
        card = simplify_scryfall_card({
            "name": "Front // Back",
            "layout": "transform",
            "card_faces": faces,
        })

        self.assertEqual(card["card_faces"], faces)
        self.assertEqual(card["layout"], "transform")

    def test_scryfall_import_preserves_hybrid_mana_symbols(self):
        """Hybrid mana symbols should be preserved exactly as Scryfall reports them."""
        from card_data_importer import simplify_scryfall_card

        card = simplify_scryfall_card({
            "name": "Hybrid Hero",
            "mana_cost": "{R/G}{R/G}",
            "colors": ["R", "G"],
            "color_identity": ["R", "G"],
        })

        self.assertEqual(card["mana_cost"], "{R/G}{R/G}")

    def test_scryfall_import_summary_counts(self):
        """Scryfall summary should count mana costs, faces, and missing parent oracle text."""
        from card_data_importer import build_scryfall_metadata_summary

        cards = [
            {"name": "Normal", "mana_cost": "{G}", "oracle_text": "Text."},
            {"name": "Land", "oracle_text": "Tap: Add {G}."},
            {"name": "Faced", "card_faces": [{"oracle_text": "Face text."}]},
        ]

        summary = build_scryfall_metadata_summary(cards, output_path="data/card_metadata.json")

        self.assertEqual(summary["loaded_cards"], 3)
        self.assertEqual(summary["cards_with_mana_cost"], 1)
        self.assertEqual(summary["cards_with_card_faces"], 1)
        self.assertEqual(summary["cards_missing_oracle_text"], 1)
        self.assertEqual(summary["output_path"], "data/card_metadata.json")

    def test_scryfall_import_writes_metadata_to_provided_output_path(self):
        """Scryfall import should write card_metadata JSON to the caller-provided path."""
        import json
        import shutil
        from pathlib import Path
        from card_data_importer import import_scryfall_metadata

        tmp_path = Path(".test_scryfall_import_tmp")
        if tmp_path.exists():
            shutil.rmtree(tmp_path)
        tmp_path.mkdir()
        self.addCleanup(lambda: shutil.rmtree(tmp_path, ignore_errors=True))
        output_path = tmp_path / "card_metadata.json"

        def fake_fetch(_url):
            return self._sample_scryfall_page([
                {
                    "name": "Hybrid Hero",
                    "mana_cost": "{R/G}",
                    "cmc": 1.0,
                    "colors": ["R", "G"],
                    "color_identity": ["R", "G"],
                    "type_line": "Creature - Hero",
                    "oracle_text": "Hybrid text.",
                    "rarity": "uncommon",
                    "set": "msh",
                    "collector_number": "42",
                    "layout": "normal",
                }
            ])

        result = import_scryfall_metadata("msh", output_path=output_path, fetch_page=fake_fetch, print_summary=False)
        written = json.loads(output_path.read_text(encoding="utf-8"))

        self.assertEqual(result["summary"]["loaded_cards"], 1)
        self.assertEqual(result["summary"]["output_path"], str(output_path).replace("\\", "/"))
        self.assertEqual(written[0]["name"], "Hybrid Hero")
        self.assertEqual(written[0]["mana_cost"], "{R/G}")
    def test_processed_metadata_display_cost_converts_scryfall_symbols(self):
        """Display cost should compact Scryfall symbols while preserving hybrid slash text."""
        from card_data_importer import display_mana_cost

        self.assertEqual(display_mana_cost("{3}{R/G}"), "3R/G")

    def test_processed_metadata_land_display_cost_is_land(self):
        """Lands with no mana cost should display as Land."""
        from card_data_importer import process_card_metadata_record

        card = process_card_metadata_record({
            "name": "Training Grounds",
            "type_line": "Land",
            "cmc": 0.0,
        })

        self.assertEqual(card["display_cost"], "Land")
        self.assertEqual(card["mana_cost"], "")

    def test_processed_metadata_type_flags(self):
        """Processed records should expose basic type flags for app use."""
        from card_data_importer import process_card_metadata_record

        creature = process_card_metadata_record({
            "name": "Heroic Recruit",
            "mana_cost": "{1}{G}",
            "type_line": "Creature - Hero",
        })
        land = process_card_metadata_record({
            "name": "City Street",
            "type_line": "Artifact Land",
        })

        self.assertTrue(creature["is_creature"])
        self.assertFalse(creature["is_land"])
        self.assertTrue(creature["is_spell"])
        self.assertTrue(land["is_land"])
        self.assertTrue(land["is_artifact"])
        self.assertFalse(land["is_spell"])

    def test_processed_metadata_uses_front_face_fallback(self):
        """Missing parent mana, type, and text should fall back to the front face."""
        from card_data_importer import process_card_metadata_record

        faces = [
            {
                "name": "Front Hero",
                "mana_cost": "{2}{W}",
                "type_line": "Creature - Hero",
                "oracle_text": "Front face text.",
            },
            {
                "name": "Back Hero",
                "type_line": "Creature - Hero",
                "oracle_text": "Back face text.",
            },
        ]
        card = process_card_metadata_record({
            "name": "Front Hero // Back Hero",
            "cmc": 3.0,
            "layout": "transform",
            "card_faces": faces,
        })

        self.assertEqual(card["mana_cost"], "{2}{W}")
        self.assertEqual(card["display_cost"], "2W")
        self.assertEqual(card["type_line"], "Creature - Hero")
        self.assertEqual(card["oracle_text"], "Front face text.")
        self.assertEqual(card["card_faces"], faces)
        self.assertTrue(card["is_creature"])

    def test_processed_metadata_preserves_hybrid_mana(self):
        """Hybrid mana should remain clearly hybrid in both raw and display costs."""
        from card_data_importer import process_card_metadata_record

        card = process_card_metadata_record({
            "name": "Hybrid Hero",
            "mana_cost": "{R/G}{R/G}",
            "type_line": "Creature - Hero",
        })

        self.assertEqual(card["mana_cost"], "{R/G}{R/G}")
        self.assertEqual(card["display_cost"], "R/GR/G")

    def test_processed_metadata_writes_output_to_provided_path(self):
        """Processing should write processed card records to the caller-provided path."""
        import json
        import shutil
        from pathlib import Path
        from card_data_importer import process_metadata_file

        tmp_path = Path(".test_processed_cards_tmp")
        if tmp_path.exists():
            shutil.rmtree(tmp_path)
        tmp_path.mkdir()
        self.addCleanup(lambda: shutil.rmtree(tmp_path, ignore_errors=True))
        input_path = tmp_path / "card_metadata.json"
        output_path = tmp_path / "processed_cards.json"
        input_path.write_text(json.dumps([
            {
                "name": "Repulsor Blast",
                "mana_cost": "{1}{R}",
                "cmc": 2.0,
                "colors": ["R"],
                "color_identity": ["R"],
                "type_line": "Instant",
                "oracle_text": "Deal damage.",
                "rarity": "common",
                "set": "msh",
                "collector_number": "101",
                "layout": "normal",
            }
        ]), encoding="utf-8")

        result = process_metadata_file(input_path=input_path, output_path=output_path, print_summary=False)
        written = json.loads(output_path.read_text(encoding="utf-8"))

        self.assertEqual(result["summary"]["processed_cards"], 1)
        self.assertEqual(written[0]["name"], "Repulsor Blast")
        self.assertEqual(written[0]["display_cost"], "1R")
        self.assertTrue(written[0]["is_instant"])

    def test_processed_metadata_summary_counts(self):
        """Processed summary should count lands, creatures, faces, and missing fields."""
        from card_data_importer import build_processed_cards_summary, process_card_metadata

        raw_cards = [
            {"name": "Land", "type_line": "Land", "oracle_text": "Tap: Add {G}."},
            {"name": "Creature", "mana_cost": "{G}", "type_line": "Creature - Hero", "oracle_text": "Text."},
            {"name": "Faced", "card_faces": [{"type_line": "Creature - Hero", "oracle_text": "Face text."}]},
            {"name": "Blank", "type_line": "Sorcery"},
        ]
        processed = process_card_metadata(raw_cards)
        summary = build_processed_cards_summary(raw_cards, processed, output_path="data/processed_cards.json")

        self.assertEqual(summary["loaded_cards"], 4)
        self.assertEqual(summary["processed_cards"], 4)
        self.assertEqual(summary["lands"], 1)
        self.assertEqual(summary["creatures"], 2)
        self.assertEqual(summary["cards_with_card_faces"], 1)
        self.assertEqual(summary["cards_missing_mana_cost"], 3)
        self.assertEqual(summary["cards_missing_oracle_text"], 1)
        self.assertEqual(summary["output_path"], "data/processed_cards.json")

class TestRealDeckLoading(unittest.TestCase):

    def _write_deck_file(self, name, content):
        from pathlib import Path
        import shutil

        tmp_path = Path(".test_deck_parser_tmp")
        tmp_path.mkdir(exist_ok=True)
        self.addCleanup(lambda: shutil.rmtree(tmp_path, ignore_errors=True))
        deck_path = tmp_path / name
        deck_path.write_text(content, encoding="utf-8")
        return deck_path

    def test_simple_deck_file_parser_expands_counts(self):
        from skills.parse_deck import parse_decklist

        deck_path = self._write_deck_file("simple.txt", "8 Island\n7 Forest\n1 Bruce Banner\n2 Undercover Skrull\n")
        deck = parse_decklist(str(deck_path))

        self.assertEqual(len(deck), 18)
        self.assertEqual(deck.count("Island"), 8)
        self.assertEqual(deck.count("Forest"), 7)
        self.assertEqual(deck.count("Bruce Banner"), 1)
        self.assertEqual(deck.count("Undercover Skrull"), 2)

    def test_arena_export_parser_loads_only_deck_section(self):
        from skills.parse_deck import parse_decklist

        deck_path = self._write_deck_file("arena.txt", "Deck\n8 Island\n1 Bruce Banner (MSH) 49\n\nSideboard\n1 Hex Magic (MSH) 145\n")
        deck = parse_decklist(str(deck_path))

        self.assertEqual(deck.count("Island"), 8)
        self.assertEqual(deck.count("Bruce Banner"), 1)
        self.assertNotIn("Hex Magic", deck)

    def test_sideboard_section_is_ignored(self):
        from skills.parse_deck import parse_decklist

        deck_path = self._write_deck_file("sideboard.txt", "Deck\n1 Forest\nSideboard\n3 Undercover Skrull (MSH) 194\n")
        deck = parse_decklist(str(deck_path))

        self.assertEqual(deck, ["Forest"])

    def test_arena_suffix_is_stripped_correctly(self):
        from skills.parse_deck import parse_decklist

        deck_path = self._write_deck_file("suffix.txt", "Deck\n1 Bruce Banner (MSH) 49\n")
        deck = parse_decklist(str(deck_path))

        self.assertEqual(deck, ["Bruce Banner"])

    def test_basic_lands_load_correctly(self):
        from skills.parse_deck import get_card_metadata, parse_decklist

        deck_path = self._write_deck_file("basics.txt", "1 Plains\n1 Island\n1 Swamp\n1 Mountain\n1 Forest\n")
        deck = parse_decklist(str(deck_path))

        self.assertEqual(deck, ["Plains", "Island", "Swamp", "Mountain", "Forest"])
        self.assertEqual(get_card_metadata("Plains")["colors"], ["W"])
        self.assertEqual(get_card_metadata("Island")["colors"], ["U"])
        self.assertEqual(get_card_metadata("Swamp")["colors"], ["B"])

    def test_duplicate_cards_are_preserved(self):
        from skills.parse_deck import parse_decklist

        deck_path = self._write_deck_file("duplicates.txt", "Deck\n4 Undercover Skrull (MSH) 194\n")
        deck = parse_decklist(str(deck_path))

        self.assertEqual(deck, ["Undercover Skrull"] * 4)

    def test_unknown_card_gives_friendly_error(self):
        from skills.parse_deck import UnknownCardMetadataError, parse_decklist

        deck_path = self._write_deck_file("unknown.txt", "Deck\n1 Totally Fake Card (MSH) 999\n")

        with self.assertRaises(UnknownCardMetadataError) as raised:
            parse_decklist(str(deck_path))
        self.assertIn("Missing card metadata for 'Totally Fake Card'", str(raised.exception))

    def test_default_sample_deck_still_works_when_deck_file_is_omitted(self):
        import main as coach_cli
        from skills.parse_deck import parse_decklist

        args = coach_cli.parse_args([])
        deck = parse_decklist(args.deck_file)

        self.assertEqual(args.deck_file, "data/sample_deck.txt")
        self.assertEqual(len(deck), 40)
        self.assertEqual(deck.count("Forest"), 9)
        self.assertEqual(deck.count("Mountain"), 8)

    def test_loaded_msh_card_has_cost_and_type_from_metadata(self):
        from skills.parse_deck import get_card_metadata, parse_decklist

        deck_path = self._write_deck_file("bruce.txt", "Deck\n1 Bruce Banner (MSH) 49\n")
        deck = parse_decklist(str(deck_path))
        meta = get_card_metadata(deck[0])

        self.assertEqual(deck, ["Bruce Banner"])
        self.assertEqual(meta["display_cost"], "U")
        self.assertEqual(meta["mana_value"], 1)
        self.assertIn("Creature", meta["card_type"])
        self.assertIn("Human Scientist Hero", meta["card_type"])
if __name__ == "__main__":
    unittest.main()

