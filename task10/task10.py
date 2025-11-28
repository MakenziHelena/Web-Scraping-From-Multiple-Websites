"""
SARSA (State-Action-Reward-State-Action) Reinforcement Learning Algorithm
Pure Python implementation without any third-party libraries

This script demonstrates the SARSA algorithm on a simple GridWorld environment.
The agent learns to navigate from start to goal while avoiding holes.

Key parameters you can adjust:
- Grid size (width x height)
- Learning rate (alpha): how fast the agent learns
- Discount factor (gamma): how much future rewards matter
- Exploration rate (epsilon): probability of random action
- Number of episodes: how long to train
"""

import random


class GridWorld:
    """
    A simple grid world environment where:
    - Agent starts at (0,0) 
    - Goal is at bottom-right corner
    - Holes cause negative reward and end episode
    - Agent gets +1 for reaching goal, -1 for holes, 0 otherwise
    """
    
    def __init__(self, width=4, height=4, start=(0, 0), goal=None, holes=None):
        self.width = width
        self.height = height
        self.start = start
        self.goal = goal if goal else (height-1, width-1)  # Default: bottom-right
        self.holes = holes if holes else [(1, 1), (2, 2)]  # Default holes
        self.agent_pos = self.start
        
        print(f"GridWorld created: {width}x{height}")
        print(f"Start: {self.start}, Goal: {self.goal}")
        print(f"Holes: {self.holes}")
    
    def reset(self):
        """Reset agent to starting position and return initial state"""
        self.agent_pos = self.start
        return self.agent_pos
    
    def step(self, action):
        """
        Take an action and return (next_state, reward, done)
        Actions: 0=up, 1=right, 2=down, 3=left
        """
        row, col = self.agent_pos
        
        # Apply action with boundary checks
        if action == 0:  # up
            row = max(0, row - 1)
        elif action == 1:  # right
            col = min(self.width - 1, col + 1)
        elif action == 2:  # down
            row = min(self.height - 1, row + 1)
        elif action == 3:  # left
            col = max(0, col - 1)
        
        self.agent_pos = (row, col)
        
        # Calculate reward and check if episode is done
        if self.agent_pos == self.goal:
            reward = 1.0
            done = True
        elif self.agent_pos in self.holes:
            reward = -1.0
            done = True
        else:
            reward = 0.0
            done = False
        
        return self.agent_pos, reward, done
    
    def print_grid(self, agent_pos=None):
        """Print visual representation of the grid"""
        if agent_pos is None:
            agent_pos = self.agent_pos
            
        print("\nGrid:")
        for r in range(self.height):
            row_str = ""
            for c in range(self.width):
                if (r, c) == agent_pos:
                    row_str += "A "  # Agent
                elif (r, c) == self.goal:
                    row_str += "G "  # Goal
                elif (r, c) in self.holes:
                    row_str += "H "  # Hole
                else:
                    row_str += ". "  # Empty
            print(row_str)


class SARSAAgent:
    """
    SARSA Agent that learns using the SARSA update rule:
    Q(s,a) = Q(s,a) + α[r + γQ(s',a') - Q(s,a)]
    """
    
    def __init__(self, alpha=0.1, gamma=0.99, epsilon=0.1):
        self.alpha = alpha        # Learning rate
        self.gamma = gamma        # Discount factor  
        self.epsilon = epsilon    # Exploration rate
        self.actions = [0, 1, 2, 3]  # up, right, down, left
        self.Q = {}              # Q-table as nested dictionary
        
        print(f"SARSA Agent created with alpha={alpha}, gamma={gamma}, epsilon={epsilon}")
    
    def _ensure_state_exists(self, state):
        """Initialize Q-values for a new state if not seen before"""
        if state not in self.Q:
            self.Q[state] = {action: 0.0 for action in self.actions}
    
    def choose_action(self, state):
        """
        Choose action using epsilon-greedy policy:
        - With probability epsilon: choose random action (explore)
        - With probability 1-epsilon: choose best known action (exploit)
        """
        self._ensure_state_exists(state)
        
        if random.random() < self.epsilon:
            # Explore: random action
            return random.choice(self.actions)
        else:
            # Exploit: best action (highest Q-value)
            return max(self.actions, key=lambda a: self.Q[state][a])
    
    def update(self, state, action, reward, next_state, next_action):
        """
        SARSA update rule:
        Q(s,a) = Q(s,a) + alpha[r + gamma*Q(s',a') - Q(s,a)]
        """
        self._ensure_state_exists(state)
        self._ensure_state_exists(next_state)
        
        # Current Q-value
        current_q = self.Q[state][action]
        
        # Next Q-value (for SARSA, we use the actual next action chosen)
        next_q = self.Q[next_state][next_action]
        
        # SARSA update
        td_target = reward + self.gamma * next_q
        td_error = td_target - current_q
        self.Q[state][action] = current_q + self.alpha * td_error
    
    def print_policy(self, env):
        """Print the learned policy for each state"""
        action_symbols = {0: '^', 1: '>', 2: 'v', 3: '<'}
        
        print("\nLearned Policy:")
        for r in range(env.height):
            row_str = ""
            for c in range(env.width):
                state = (r, c)
                if state == env.goal:
                    row_str += "G "
                elif state in env.holes:
                    row_str += "H "
                elif state in self.Q:
                    best_action = max(self.actions, key=lambda a: self.Q[state][a])
                    row_str += action_symbols[best_action] + " "
                else:
                    row_str += "? "
            print(row_str)


def main():
    """
    Main training loop demonstrating SARSA learning
    """
    print("=" * 50)
    print("SARSA Learning Demo")
    print("=" * 50)
    
    # Create environment and agent
    env = GridWorld(width=4, height=4, holes=[(1, 1), (2, 2)])
    agent = SARSAAgent(alpha=0.1, gamma=0.99, epsilon=0.1)
    
    # Training parameters
    num_episodes = 1000
    max_steps_per_episode = 100
    
    print(f"\nStarting training for {num_episodes} episodes...")
    
    # Training loop
    episode_rewards = []
    
    for episode in range(num_episodes):
        # Start new episode
        state = env.reset()
        action = agent.choose_action(state)
        
        total_reward = 0
        steps = 0
        
        # Episode loop (until done or max steps)
        for step in range(max_steps_per_episode):
            # Take action and observe result
            next_state, reward, done = env.step(action)
            
            # Choose next action
            next_action = agent.choose_action(next_state)
            
            # SARSA update
            agent.update(state, action, reward, next_state, next_action)
            
            # Move to next state-action pair
            state = next_state
            action = next_action
            
            total_reward += reward
            steps += 1
            
            if done:
                break
        
        episode_rewards.append(total_reward)
        
        # Print progress every 100 episodes
        if (episode + 1) % 100 == 0:
            avg_reward = sum(episode_rewards[-100:]) / 100
            print(f"Episode {episode + 1}: Average reward (last 100) = {avg_reward:.2f}")
    
    print("\nTraining completed!")
    
    # Show final performance
    recent_avg = sum(episode_rewards[-100:]) / 100
    print(f"Final average reward (last 100 episodes): {recent_avg:.2f}")
    
    # Display learned policy
    agent.print_policy(env)
    
    # Test the learned policy (greedy evaluation)
    print("\n" + "=" * 30)
    print("Testing Learned Policy")
    print("=" * 30)
    
    # Temporarily set epsilon to 0 for pure exploitation
    original_epsilon = agent.epsilon
    agent.epsilon = 0.0
    
    # Run a few test episodes
    for test_ep in range(3):
        print(f"\nTest Episode {test_ep + 1}:")
        state = env.reset()
        path = [state]
        total_reward = 0
        
        for step in range(max_steps_per_episode):
            action = agent.choose_action(state)
            state, reward, done = env.step(action)
            path.append(state)
            total_reward += reward
            
            if done:
                break
        
        print(f"Path: {' -> '.join(map(str, path))}")
        print(f"Total reward: {total_reward}, Steps: {len(path)-1}")
        
        if state == env.goal:
            print("Success: Successfully reached goal!")
        elif state in env.holes:
            print("Failed: Fell into hole")
        else:
            print("Failed: Did not finish")
    
    # Restore original epsilon
    agent.epsilon = original_epsilon
    
    # Show some Q-values for inspection
    print("\nSample Q-values:")
    for state in sorted(agent.Q.keys()):  # Show first 6 states
        if state not in env.holes and state != env.goal:
            q_vals = agent.Q[state]
            best_action = max(q_vals.keys(), key=lambda a: q_vals[a])
            print(f"State {state}: Q-values = {q_vals}, Best action = {best_action}")


if __name__ == "__main__":
    main()