"""
sarsa.py - A simple implementation of SARSA on GridWorld using pure Python.

Environment:
- 4x4 grid
- Start at (0,0), goal at (3,3)
- Holes at [(1,1), (2,2)]
- Reward: +1 (goal), -1 (hole or max steps), 0 otherwise

How to run:
$ python sarsa.py
"""

import random

# Define the GridWorld environment
class GridWorld:
    def __init__(self, width=4, height=4, start=(0, 0), goal=(3, 3), holes=None):
        self.width = width
        self.height = height
        self.start = start
        self.goal = goal
        self.holes = holes if holes else [(1, 1), (2, 2)]
        self.reset()

    def reset(self):
        self.pos = list(self.start)
        return tuple(self.pos)

    def step(self, action):
        # Move based on action: 0=up, 1=right, 2=down, 3=left
        if action == 0 and self.pos[0] > 0:
            self.pos[0] -= 1
        elif action == 1 and self.pos[1] < self.width - 1:
            self.pos[1] += 1
        elif action == 2 and self.pos[0] < self.height - 1:
            self.pos[0] += 1
        elif action == 3 and self.pos[1] > 0:
            self.pos[1] -= 1

        pos_tuple = tuple(self.pos)

        if pos_tuple == self.goal:
            return pos_tuple, 1, True
        elif pos_tuple in self.holes:
            return pos_tuple, -1, True
        else:
            return pos_tuple, 0, False

# Define the SARSA Agent
class SARSAAgent:
    def __init__(self, alpha=0.1, gamma=0.99, epsilon=1.0, epsilon_decay=0.995, epsilon_min=0.01):
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon
        self.epsilon_decay = epsilon_decay
        self.epsilon_min = epsilon_min
        self.actions = [0, 1, 2, 3]  # up, right, down, left
        self.Q = {}  # Q-table: {(state): {action: value}}

    def _ensure_state_exists(self, state):
        if state not in self.Q:
            self.Q[state] = {a: 0.0 for a in self.actions}

    def choose_action(self, state):
        self._ensure_state_exists(state)
        if random.random() < self.epsilon:
            return random.choice(self.actions)
        else:
            return max(self.Q[state], key=self.Q[state].get)

    def update(self, state, action, reward, next_state, next_action):
        self._ensure_state_exists(next_state)
        predict = self.Q[state][action]
        target = reward + self.gamma * self.Q[next_state][next_action]
        self.Q[state][action] += self.alpha * (target - predict)

    def decay_epsilon(self):
        if self.epsilon > self.epsilon_min:
            self.epsilon *= self.epsilon_decay

# Main training loop
def main():
    env = GridWorld()
    agent = SARSAAgent()
    episodes = 1000
    max_steps = 100

    for ep in range(episodes):
        state = env.reset()
        action = agent.choose_action(state)
        total_reward = 0

        for step in range(max_steps):
            next_state, reward, done = env.step(action)
            next_action = agent.choose_action(next_state)
            agent.update(state, action, reward, next_state, next_action)

            state, action = next_state, next_action
            total_reward += reward

            if done:
                break

        agent.decay_epsilon()
        print(f"Episode {ep+1}: Total reward = {total_reward}")

    # Evaluation run (greedy)
    print("\n=== Evaluation with greedy policy ===")
    agent.epsilon = 0.0
    state = env.reset()
    path = [state]

    for _ in range(max_steps):
        action = agent.choose_action(state)
        next_state, reward, done = env.step(action)
        path.append(next_state)
        state = next_state
        if done:
            break

    print("Path taken:", path)
    print("Final reward:", reward)

    # Print Q-table
    print("\nFinal Q-table:")
    for state in sorted(agent.Q):
        print(f"{state}: {agent.Q[state]}")

if __name__ == "__main__":
    main()
