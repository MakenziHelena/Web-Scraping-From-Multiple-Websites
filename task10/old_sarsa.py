
import numpy as np

class SarsaAgent:
    def __init__(self, state_space_size, action_space_size, learning_rate=0.1, discount_factor=0.99, epsilon=1.0, epsilon_decay=0.995, epsilon_min=0.01):
        self.q_table = np.zeros((state_space_size, action_space_size))
        self.learning_rate = learning_rate
        self.discount_factor = discount_factor
        self.epsilon = epsilon
        self.epsilon_decay = epsilon_decay
        self.epsilon_min = epsilon_min

    def choose_action(self, state):
        if np.random.rand() < self.epsilon:
            return np.random.choice(self.q_table.shape[1])
        else:
            return np.argmax(self.q_table[state, :])

    def update_q_table(self, state, action, reward, next_state, next_action):
        predict = self.q_table[state, action]
        target = reward + self.discount_factor * self.q_table[next_state, next_action]
        self.q_table[state, action] += self.learning_rate * (target - predict)

        if self.epsilon > self.epsilon_min:
            self.epsilon *= self.epsilon_decay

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
            print(f"Episode {episode + 1}/{episodes} finished.")

    print("Training finished.")
    print("Q-table:")
    print(agent.q_table)

if __name__ == "__main__":
    main()
