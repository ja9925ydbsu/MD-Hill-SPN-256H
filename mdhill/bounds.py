"""Count-only activity lower bounds for the Appendix A schedule."""
from .reference import TIERS


def active_bound(rounds):
    if type(rounds) is not int or rounds < 1:
        raise ValueError("Expected a positive integer round count")
    weights = range(1, 33)
    costs = list(weights)
    for layer in range(4 * rounds - 1):
        threshold = TIERS[layer % len(TIERS)] + 1
        costs = [v + min(costs[max(0, threshold - v - 1):]) for v in weights]
    return min(costs)


if __name__ == "__main__":
    print("rounds,active_lower_bound,differential_weight_lower_bound,linear_weight_lower_bound")
    for rounds in range(1, 13):
        count = active_bound(rounds)
        print(rounds, count, 6 * count, 3 * count, sep=",")
