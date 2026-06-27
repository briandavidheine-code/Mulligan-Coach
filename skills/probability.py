import math

def hypergeometric_cumulative(k: int, n: int, K: int, N: int) -> float:
    """
    Calculates the cumulative probability of drawing at least k successes in n draws,
    from a total population of size N containing K successes.
    """
    # Safeguard bounds
    if k <= 0:
        return 1.0
    if n <= 0 or K <= 0 or N <= 0:
        return 0.0
    if n < k or K < k or N - K < n - k:
        return 0.0
        
    total_ways = math.comb(N, n)
    if total_ways == 0:
        return 0.0
        
    prob = 0.0
    # Sum the combinations for x successes from k to n (at least k)
    for x in range(k, min(n, K) + 1):
        if n - x <= N - K:
            ways_success = math.comb(K, x)
            ways_fail = math.comb(N - K, n - x)
            prob += (ways_success * ways_fail) / total_ways
            
    return min(1.0, max(0.0, prob))

def calculate_land_draw_probability(deck_size: int, total_lands: int, hand_lands: int, turn: int) -> float:
    """
    Calculates the hypergeometric probability of drawing at least one additional land
    by the given turn (assuming on the play, which yields turn - 1 draws).
    """
    draws = max(0, turn - 1)
    deck_lands_remaining = total_lands - hand_lands
    remaining_deck_size = deck_size - 7  # 7-card opening hand is drawn
    
    # We want at least 1 more land
    return round(hypergeometric_cumulative(1, draws, deck_lands_remaining, remaining_deck_size), 4)

def run_monte_carlo_simulation(deck: list, hand: list, simulations: int = 10000) -> float:
    """
    Placeholder function for Monte Carlo simulation of playability.
    Simulates playing out the game to see how often spells in the hand are castable on curve.
    """
    # TODO: Implement Monte Carlo simulation in V2.
    return 0.0

def calculate_hand_percentile(deck: list, hand: list, num_simulations: int = 1000, seed: int = None) -> float:
    """
    Runs a Monte Carlo simulation generating random legal 7-card opening hands from the deck,
    evaluates each hand, and calculates the percentile score of the current hand.
    
    Uses standard random sampling to prevent external dependencies. Resolves circular
    imports by importing the evaluation logic inside the function.
    """
    import random
    from skills.evaluate_hand import evaluate_opening_hand
    
    if not deck or len(deck) < 7:
        raise ValueError("Deck must contain at least 7 cards to draw an opening hand.")
        
    # Get the score of the hand we are evaluating
    current_eval = evaluate_opening_hand(hand)
    current_score = current_eval["hand_score"]
    
    # Initialize the random number generator
    rng = random.Random(seed) if seed is not None else random
    
    # Run simulation
    less_or_equal_count = 0
    
    for _ in range(num_simulations):
        # rng.sample draws 7 unique elements by index (without replacement),
        # correctly preserving multiple copies of the same card if present in the deck.
        simulated_hand = rng.sample(deck, 7)
        simulated_eval = evaluate_opening_hand(simulated_hand)
        if simulated_eval["hand_score"] <= current_score:
            less_or_equal_count += 1
            
    percentile = (less_or_equal_count / num_simulations) * 100
    return round(percentile, 1)

