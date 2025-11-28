import random

class SarsaAgent:
    def __init__(self, state_space_size, action_space_size, learning_rate=0.1, 
                 discount_factor=0.99, epsilon=1.0, epsilon_decay=0.995, epsilon_min=0.01):
        # Initialize Q-table as a list of lists
        self.q_table = [[0.0 for _ in range(action_space_size)] for _ in range(state_space_size)]
        self.learning_rate = learning_rate
        self.discount_factor = discount_factor
        self.epsilon = epsilon
        self.epsilon_decay = epsilon_decay
        self.epsilon_min = epsilon_min
        self.action_names = ["Up", "Down", "Left", "Right"]

    def choose_action(self, state):
        if random.random() < self.epsilon:
            return random.randint(0, len(self.q_table[0]) - 1)
        else:
            # Find max Q-value for this state
            max_q = max(self.q_table[state])
            # Get all actions with max Q-value (in case of ties)
            best_actions = [i for i, q in enumerate(self.q_table[state]) if q == max_q]
            return random.choice(best_actions)

    def update_q_table(self, state, action, reward, next_state, next_action):
        predict = self.q_table[state][action]
        target = reward + self.discount_factor * self.q_table[next_state][next_action]
        self.q_table[state][action] += self.learning_rate * (target - predict)

        if self.epsilon > self.epsilon_min:
            self.epsilon *= self.epsilon_decay

    def print_q_table(self, grid_size):
        """Print the Q-table in a readable grid format"""
        print("\nFinal Q-table:")
        print("State (row,col)", end="")
        for action_name in self.action_names:
            print(f"{action_name:>12}", end="")
        print("\n" + "="*(12 + 12*len(self.action_names)))
        
        for state in range(len(self.q_table)):
            row = state // grid_size
            col = state % grid_size
            print(f"({row},{col})", end="")
            for action in range(len(self.q_table[state])):
                print(f"{self.q_table[state][action]:12.4f}", end="")
            print()

class GridWorld:
    def __init__(self, size=5):
        self.size = size
        self.agent_pos = [0, 0]
        self.goal_pos = [size - 1, size - 1]
        self.obstacle_pos = [[1, 1], [2, 2], [3, 3]]

    def reset(self):
        self.agent_pos = [0, 0]
        return self.get_state()

    def get_state(self):
        return self.agent_pos[0] * self.size + self.agent_pos[1]

    def step(self, action):
        if action == 0:  # up
            self.agent_pos[0] = max(0, self.agent_pos[0] - 1)
        elif action == 1:  # down
            self.agent_pos[0] = min(self.size - 1, self.agent_pos[0] + 1)
        elif action == 2:  # left
            self.agent_pos[1] = max(0, self.agent_pos[1] - 1)
        elif action == 3:  # right
            self.agent_pos[1] = min(self.size - 1, self.agent_pos[1] + 1)

        if self.agent_pos == self.goal_pos:
            reward = 1
            done = True
        elif self.agent_pos in self.obstacle_pos:
            reward = -1
            done = True
        else:
            reward = 0
            done = False

        return self.get_state(), reward, done

def main():
    env = GridWorld()
    agent = SarsaAgent(state_space_size=env.size**2, action_space_size=4)
    
    episodes = 1000
    for episode in range(episodes):
        state = env.reset()
        action = agent.choose_action(state)
        done = False

        while not done:
            next_state, reward, done = env.step(action)
            next_action = agent.choose_action(next_state)
            agent.update_q_table(state, action, reward, next_state, next_action)
            state = next_state
            action = next_action

        if (episode + 1) % 100 == 0:
            print(f"Episode {episode + 1}/{episodes} finished. Epsilon: {agent.epsilon:.3f}")

    print("\nTraining finished.")
    agent.print_q_table(env.size)
    
    # Run a test episode with epsilon=0 (greedy policy)
    print("\nRunning test episode with greedy policy:")
    agent.epsilon = 0
    state = env.reset()
    done = False
    steps = 0
    max_steps = 100
    
    while not done and steps < max_steps:
        action = agent.choose_action(state)
        next_state, reward, done = env.step(action)
        row = next_state // env.size
        col = next_state % env.size
        print(f"Step {steps+1}: Action {agent.action_names[action]} -> Position ({row}, {col})")
        state = next_state
        steps += 1
        
    if done:
        if [row, col] == env.goal_pos:
            print("Reached the goal!")
        else:
            print("Hit an obstacle!")
    else:
        print("Max steps reached without completing episode.")

if __name__ == "__main__":
    main()