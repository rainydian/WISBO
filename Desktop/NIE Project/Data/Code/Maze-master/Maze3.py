from collections import deque
import time
import os

# 带有多个宝石的可行解。step
class Maze:
    def __init__(self, grid):
        """
        初始化迷宫类。

        参数:
            grid (list[list[int]]): 二维列表表示的迷宫，其中 1 表示可通行，0 表示障碍。
        """
        self.grid = grid
        self.rows = len(grid)
        self.cols = len(grid[0])
        self.directions = ["UP", "RIGHT", "DOWN", "LEFT"]  # 顺时针方向定义
        self.moves = {"UP": (-1, 0), "RIGHT": (0, 1), "DOWN": (1, 0), "LEFT": (0, -1)}  # 每个方向的移动增量
        self.direction_symbols = {"UP": "^", "RIGHT": ">", "DOWN": "v", "LEFT": "<"}

    def solve_with_orientation(self, start, end, initial_direction):
        """
        使用带朝向的广度优先搜索算法解决迷宫问题。

        参数:
            start (tuple[int, int]): 起点坐标 (row, col)。
            end (tuple[int, int]): 终点坐标 (row, col)。
            initial_direction (str): 主角的初始朝向，可选值为 "UP", "RIGHT", "DOWN", "LEFT"。

        返回:
            list[str]: 解决迷宫的动作序列，包括 "Move Forward", "Turn Left", "Turn Right", "Turn Back"。
                       如果无法到达终点，返回 None。
        """
        visited = set()  # 用于记录访问过的状态 (位置 + 朝向)
        queue = deque([(start, initial_direction, [])])  # 队列包含位置、朝向和动作序列

        while queue:
            (current_row, current_col), current_direction, actions = queue.popleft()

            # 如果到达终点，返回动作序列
            if (current_row, current_col) == end:
                return actions

            # 如果当前状态已访问过，跳过
            if (current_row, current_col, current_direction) in visited:
                continue

            # 标记当前状态为已访问
            visited.add((current_row, current_col, current_direction))

            # 遍历所有可能的方向
            for direction in self.directions:
                dr, dc = self.moves[direction]
                next_row, next_col = current_row + dr, current_col + dc

                # 检查下一个位置是否在迷宫范围内且可通行
                if 0 <= next_row < self.rows and 0 <= next_col < self.cols and self.grid[next_row][next_col] == 1:
                    # 计算从当前朝向到目标方向的转向动作
                    current_index = self.directions.index(current_direction)
                    target_index = self.directions.index(direction)
                    turn_actions = []

                    # 根据方向索引差值计算转向
                    if target_index != current_index:
                        diff = (target_index - current_index) % 4
                        if diff == 1:
                            turn_actions.append("Turn Right")
                        elif diff == 2:
                            turn_actions.append("Turn Back")
                        elif diff == 3:
                            turn_actions.append("Turn Left")

                    # 添加前进动作
                    turn_actions.append("Move Forward")

                    # 将新状态加入队列
                    queue.append(((next_row, next_col), direction, actions + turn_actions))

        # 如果队列为空且未找到路径，返回 None
        return None

    def solve_with_gem(self, start, end, gem_position, initial_direction):
        """
        使用带宝石要求的广度优先搜索算法解决迷宫问题。

        参数:
            start (tuple[int, int]): 起点坐标 (row, col)。
            end (tuple[int, int]): 终点坐标 (row, col)。
            gem_position (tuple[int, int]): 宝石的位置 (row, col)。
            initial_direction (str): 主角的初始朝向。

        返回:
            list[str]: 解决迷宫的动作序列，包括 "Move Forward", "Turn Left", "Turn Right", "Turn Back"。
                       如果无法到达终点，返回 None。
        """
        visited = set()  # 用于记录访问过的状态 (位置 + 朝向 + 是否获取宝石)
        queue = deque([(start, initial_direction, False, [])])  # 队列包含位置、朝向、是否获取宝石和动作序列

        while queue:
            (current_row, current_col), current_direction, has_gem, actions = queue.popleft()

            # 如果到达终点且已获取宝石，返回动作序列
            if (current_row, current_col) == end and has_gem:
                return actions

            # 如果当前状态已访问过，跳过
            if (current_row, current_col, current_direction, has_gem) in visited:
                continue

            # 标记当前状态为已访问
            visited.add((current_row, current_col, current_direction, has_gem))

            # 检查是否到达宝石位置
            if (current_row, current_col) == gem_position:
                has_gem = True

            # 遍历所有可能的方向
            for direction in self.directions:
                dr, dc = self.moves[direction]
                next_row, next_col = current_row + dr, current_col + dc

                # 检查下一个位置是否在迷宫范围内且可通行
                if 0 <= next_row < self.rows and 0 <= next_col < self.cols and self.grid[next_row][next_col] == 1:
                    # 计算从当前朝向到目标方向的转向动作
                    current_index = self.directions.index(current_direction)
                    target_index = self.directions.index(direction)
                    turn_actions = []

                    # 根据方向索引差值计算转向
                    if target_index != current_index:
                        diff = (target_index - current_index) % 4
                        if diff == 1:
                            turn_actions.append("Turn Right")
                        elif diff == 2:
                            turn_actions.append("Turn Back")
                        elif diff == 3:
                            turn_actions.append("Turn Left")

                    # 添加前进动作
                    turn_actions.append("Move Forward")

                    # 将新状态加入队列
                    queue.append(((next_row, next_col), direction, has_gem, actions + turn_actions))

        # 如果队列为空且未找到路径，返回 None
        return None

    def solve_with_gems(self, start, end, gem_positions, initial_direction):
        """
        使用带多个宝石要求的广度优先搜索算法解决迷宫问题。

        参数:
            start (tuple[int, int]): 起点坐标 (row, col)。
            end (tuple[int, int]): 终点坐标 (row, col)。
            gem_positions (list[tuple[int, int]]): 宝石的位置列表 [(row1, col1), (row2, col2), ...]。
            initial_direction (str): 主角的初始朝向。

        返回:
            list[str]: 解决迷宫的动作序列，包括 "Move Forward", "Turn Left", "Turn Right", "Turn Back"。
                       如果无法到达终点，返回 None。
        """
        visited = set()  # 用于记录访问过的状态 (位置 + 朝向 + 已收集的宝石)
        queue = deque([(start, initial_direction, frozenset(), [])])  # 队列包含位置、朝向、已收集的宝石和动作序列

        while queue:
            (current_row, current_col), current_direction, collected_gems, actions = queue.popleft()

            # 如果到达终点且已收集所有宝石，返回动作序列
            if (current_row, current_col) == end and collected_gems == frozenset(gem_positions):
                return actions

            # 如果当前状态已访问过，跳过
            if (current_row, current_col, current_direction, collected_gems) in visited:
                continue

            # 标记当前状态为已访问
            visited.add((current_row, current_col, current_direction, collected_gems))

            # 检查是否到达某个宝石位置
            if (current_row, current_col) in gem_positions:
                collected_gems = collected_gems | {(current_row, current_col)}

            # 遍历所有可能的方向
            for direction in self.directions:
                dr, dc = self.moves[direction]
                next_row, next_col = current_row + dr, current_col + dc

                # 检查下一个位置是否在迷宫范围内且可通行
                if 0 <= next_row < self.rows and 0 <= next_col < self.cols and self.grid[next_row][next_col] == 1:
                    # 计算从当前朝向到目标方向的转向动作
                    current_index = self.directions.index(current_direction)
                    target_index = self.directions.index(direction)
                    turn_actions = []

                    # 根据方向索引差值计算转向
                    if target_index != current_index:
                        diff = (target_index - current_index) % 4
                        if diff == 1:
                            turn_actions.append("Turn Right")
                        elif diff == 2:
                            turn_actions.append("Turn Back")
                        elif diff == 3:
                            turn_actions.append("Turn Left")

                    # 添加前进动作
                    turn_actions.append("Move Forward")

                    # 将新状态加入队列
                    queue.append(((next_row, next_col), direction, collected_gems, actions + turn_actions))

        # 如果队列为空且未找到路径，返回 None
        return None

    def display_maze(self, current_position, direction, gem_positions=None):
        """
        打印当前迷宫状态。

        参数:
            current_position (tuple[int, int]): 当前主角的位置 (row, col)。
            direction (str): 当前主角的朝向。
            gem_positions (list[tuple[int, int]]): 宝石的位置列表，默认为 None。
        """
        # 跨平台清屏
        os.system("cls" if os.name == "nt" else "clear")
        gem_positions = gem_positions or []  # 如果未提供宝石位置，默认为空列表
        for r in range(self.rows):
            row = ""
            for c in range(self.cols):
                if (r, c) == current_position:
                    row += self.direction_symbols[direction]  # 显示主角的朝向
                elif (r, c) in gem_positions:
                    row += "G"  # 显示宝石
                elif (r, c) == (0, 0):  # 假设 (0, 0) 是起点
                    row += "S"  # 起点
                elif (r, c) == (self.rows - 1, self.cols - 1):  # 假设右下角是终点
                    row += "E"  # 终点
                elif self.grid[r][c] == 1:
                    row += "."  # 可通行路径
                else:
                    row += "#"  # 障碍
            print(row)
        print("\n")

    def visualize_solution(self, start, end, initial_direction, actions, gem_positions=None):
        """
        动态展示主角的动作过程。

        参数:
            start (tuple[int, int]): 起点坐标 (row, col)。
            end (tuple[int, int]): 终点坐标 (row, col)。
            initial_direction (str): 主角的初始朝向。
            actions (list[str]): 动作序列，包括 "Move Forward", "Turn Left", "Turn Right", "Turn Back"。
            gem_positions (list[tuple[int, int]]): 宝石的位置列表，默认为 None。
        """
        current_position = start
        direction = initial_direction
        moves = self.moves
        collected_gems = set()  # 用于记录已收集的宝石
        remaining_gems = set(gem_positions) if gem_positions else set()  # 剩余未收集的宝石

        for action in actions:
            if action == "Move Forward":
                dr, dc = moves[direction]
                current_position = (current_position[0] + dr, current_position[1] + dc)
            elif action == "Turn Left":
                current_index = self.directions.index(direction)
                direction = self.directions[(current_index - 1) % 4]
            elif action == "Turn Right":
                current_index = self.directions.index(direction)
                direction = self.directions[(current_index + 1) % 4]
            elif action == "Turn Back":
                current_index = self.directions.index(direction)
                direction = self.directions[(current_index + 2) % 4]
            
            # 检查是否收集到宝石
            if current_position in remaining_gems:
                collected_gems.add(current_position)
                remaining_gems.remove(current_position)
            
            self.display_maze(current_position, direction, gem_positions=remaining_gems)
            time.sleep(0.5)  # 动作之间的延迟，便于观察


if __name__ == "__main__":
    # # 5x5 迷宫测试用例
    # maze_grid = [
    #     [1, 0, 1, 1, 1],
    #     [1, 0, 1, 0, 1],
    #     [1, 1, 1, 0, 1],
    #     [1, 0, 0, 0, 1],
    #     [1, 1, 1, 1, 1]
    # ]
    # start = (0, 0)
    # end = (4, 4)
    # initial_direction = "UP"
    # gem_positions = [(2, 2), (1, 4)]  

    # maze = Maze(maze_grid)
    # actions = maze.solve_with_gems(start, end, gem_positions, initial_direction)

    # if actions:
    #     maze.visualize_solution(start, end, initial_direction, actions)
    # else:
    #     print("No path found.")

    # # 10x10 迷宫测试用例
    # maze_grid_10x10 = [
    #     [1, 1, 1, 1, 1, 0, 1, 1, 1, 1],
    #     [1, 0, 0, 0, 1, 0, 1, 0, 0, 1],
    #     [1, 1, 1, 0, 1, 1, 1, 0, 1, 1],
    #     [0, 0, 1, 0, 0, 0, 1, 0, 1, 0],
    #     [1, 1, 1, 1, 1, 0, 1, 1, 1, 1],
    #     [1, 0, 0, 0, 1, 1, 1, 0, 0, 1],
    #     [1, 1, 1, 0, 0, 0, 1, 0, 1, 1],
    #     [1, 0, 1, 1, 1, 1, 1, 0, 1, 0],
    #     [1, 0, 0, 0, 0, 0, 0, 0, 1, 1],
    #     [1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
    # ]
    # start_10x10 = (0, 0)
    # end_10x10 = (9, 9)
    # initial_direction_10x10 = "UP"
    # gem_positions = [(2, 2), (1, 4)] 

    # maze_10x10 = Maze(maze_grid_10x10)
    # actions_10x10 = maze_10x10.solve_with_orientation(start_10x10, end_10x10, initial_direction_10x10)

    # if actions_10x10:
    #     maze_10x10.visualize_solution(start_10x10, end_10x10, initial_direction_10x10, actions_10x10)
    # else:
    #     print("No path found in the 10x10 maze.")

    # 优化后的 15x15 迷宫测试用例
    maze_grid_15x15 = [
        [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
        [1, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
        [1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 1, 1, 1, 0, 1],
        [1, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 0, 1, 0, 1],
        [1, 0, 1, 1, 0, 1, 1, 1, 0, 1, 1, 0, 1, 0, 1],
        [1, 0, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 1, 0, 1],
        [1, 0, 1, 0, 1, 1, 1, 1, 1, 1, 1, 0, 1, 0, 1],
        [1, 0, 1, 0, 1, 0, 0, 0, 0, 0, 1, 0, 1, 0, 1],
        [1, 0, 1, 1, 1, 0, 1, 1, 1, 0, 1, 1, 1, 0, 1],
        [1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1],
        [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1],
        [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 1],
        [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1, 0, 1],
        [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 1, 0, 1],
        [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
    ]
    start_15x15 = (0, 0)
    end_15x15 = (14, 14)
    initial_direction_15x15 = "UP"
    gem_positions = [(1, 1), (2, 0)] 

    maze_15x15 = Maze(maze_grid_15x15)
    actions_15x15 = maze_15x15.solve_with_gems(start_15x15, end_15x15, gem_positions, initial_direction_15x15)

    if actions_15x15:
        maze_15x15.visualize_solution(start_15x15, end_15x15, initial_direction_15x15, actions_15x15, gem_positions)
    else:
        print("No path found in the optimized 15x15 maze.")