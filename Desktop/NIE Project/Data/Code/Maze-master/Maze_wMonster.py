from collections import deque
import time
import os
from LogicAST import LogicAST

class Maze:
    def __init__(self, grid, start, end, gem_positions=None, monster_positions=None):
        """
        初始化迷宫类。

        参数:
            grid (list[list[int]]): 二维列表表示的迷宫，其中 1 表示可通行，0 表示障碍。
        """
        self.grid = grid
        self.rows = len(grid)
        self.cols = len(grid[0])
        self.directions = ["N", "E", "S", "W"]  # 顺时针方向定义
        self.moves = {"N": (-1, 0), "E": (0, 1), "S": (1, 0), "W": (0, -1)}  # 每个方向的移动增量
        self.direction_symbols = {"N": "^", "E": ">", "S": "v", "W": "<"}
        # 运行所需的起止点、宝石与怪物位置（从 MazeEnv 迁移至此）
        self.start = start
        self.end = end
        self.gem_positions = gem_positions or []
        self.monster_positions = monster_positions or []
        # 将怪物位置覆盖到静态网格：2 表示可走且有怪，防止 BFS 将其当作障碍绕行
        for (mr, mc) in self.monster_positions:
            if 0 <= mr < self.rows and 0 <= mc < self.cols:
                self.grid[mr][mc] = 2


    def isEnd(self, pos):
        return pos == self.end

    def canMove(self, pos, direction, grid=None):
        g = grid if grid is not None else self.grid
        dr, dc = self.moves[direction]
        nx, ny = pos[0] + dr, pos[1] + dc
        if not (0 <= nx < len(g) and 0 <= ny < len(g[0])):
            return False
        return g[nx][ny] in [1, 2]


    def Display(self, current_position, direction):
        """
        打印当前迷宫状态。

        参数:
            current_position (tuple[int, int]): 当前主角的位置 (row, col)。
            direction (str): 当前主角的朝向。
        """
        # 跨平台清屏
        os.system("cls" if os.name == "nt" else "clear")
        gem_positions = self.gem_positions or []
        start_pos = self.start
        end_pos = self.end
        for r in range(self.rows):
            row = ""
            for c in range(self.cols):
                if (r, c) == current_position:
                    row += self.direction_symbols[direction]  # 显示主角的朝向
                elif (r, c) in gem_positions:
                    row += "G"  # 显示宝石
                elif (r, c) in (self.monster_positions or []):
                    row += "M"  # 显示怪物
                elif (r, c) == start_pos:
                    row += "S"  # 起点
                elif (r, c) == end_pos:
                    row += "E"  # 终点
                elif self.grid[r][c] == 1:
                    row += "."  # 可通行路径
                else:
                    row += "#"  # 障碍
            print(row)
        print("\n")

    def DisplaySolution(self, initial_direction, actions):
        """
        动态展示主角的动作过程。

        参数:
            initial_direction (str): 主角的初始朝向。
            actions (list[str]): 动作序列，包括 "Move Forward", "Turn Left", "Turn Right", "Turn Back"。
        """
        current_position = self.start
        direction = initial_direction
        moves = self.moves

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

            self.Display(current_position, direction)
            time.sleep(0.5)  # 动作之间的延迟，便于观察

    def SolveByBFS(self, initial_direction):
        """
        使用 BFS 在收集所有宝石的前提下从 start 到 end，返回动作序列。
        约定：Maze.grid 中 1 表示可通行，0 表示障碍。
        """
        from collections import deque

        visited = set()
        start = self.start
        end = self.end
        gems_set = frozenset(self.gem_positions or [])
        q = deque([(start, initial_direction, frozenset(), [], [start])])
        while q:
            (cr, cc), cd, collected, actions, path = q.popleft()
            if (cr, cc) == end and collected == gems_set:
                return actions, path
            sk = (cr, cc, cd, collected)
            if sk in visited:
                continue
            visited.add(sk)
            if (cr, cc) in gems_set and (cr, cc) not in collected:
                collected = collected | {(cr, cc)}
            for d in self.directions:
                dr, dc = self.moves[d]
                nr, nc = cr + dr, cc + dc
                if 0 <= nr < self.rows and 0 <= nc < self.cols and self.grid[nr][nc] in [1, 2]:
                    turn_actions = []
                    ci = self.directions.index(cd)
                    ti = self.directions.index(d)
                    diff = (ti - ci) % 4
                    if diff == 1:
                        turn_actions.append("Turn Right")
                    elif diff == 2:
                        turn_actions.append("Turn Back")
                    elif diff == 3:
                        turn_actions.append("Turn Left")
                    turn_actions.append("Move Forward")
                    q.append(((nr, nc), d, collected, actions + turn_actions, path + [(nr, nc)]))
        return None


# ==============================
# 执行环境（用于执行逻辑 AST）
# ==============================
class MazeEnv:
    def __init__(self, maze, initial_dir='S'):
        # 支持将位置信息放入 Maze 实例
        # maze: Maze 实例（包含 grid、start、end、gem_positions、monster_positions）
        self.maze_obj = maze
        # 暴露与 LogicAST 兼容的属性
        self.start = maze.start
        self.end = maze.end
        self.mazeGrid = [row[:] for row in maze.grid]
        self.original = [row[:] for row in maze.grid]
        self.initial_dir = initial_dir
        self.reset()

    def reset(self):
        self.mazeGrid = [row[:] for row in self.original]
        self.pos = self.maze_obj.start
        self.dir = self.initial_dir
        self.path = [self.pos]
        self.full_path = [self.pos]
        self.move_path = [self.pos]
        self.collected_gems = set()
        self.defeated_monsters = set()
        # 将怪物位置标注到动态网格：2 表示可走且有怪物
        for (mr, mc) in (self.maze_obj.monster_positions or []):
            self.mazeGrid[mr][mc] = 2

    def is_end(self):
        return self.maze_obj.isEnd(self.pos)

    def _dir_to_delta(self):
        return {'N': (-1, 0), 'S': (1, 0), 'E': (0, 1), 'W': (0, -1)}[self.dir]

    def can_move(self):
        return self.maze_obj.canMove(self.pos, self.dir, grid=self.mazeGrid)

    def move_forward(self):
        if self.can_move():
            dx, dy = self._dir_to_delta()
            self.pos = (self.pos[0] + dx, self.pos[1] + dy)
            self.path.append(self.pos)
            self.full_path.append(self.pos)
            self.move_path.append(self.pos)
            if self.pos in (self.maze_obj.gem_positions or []) and self.pos not in self.collected_gems:
                self.collected_gems.add(self.pos)

    def turn_left(self):
        dirs = ['N', 'W', 'S', 'E']
        self.dir = dirs[(dirs.index(self.dir) + 1) % 4]

    def turn_right(self):
        dirs = ['N', 'E', 'S', 'W']
        self.dir = dirs[(dirs.index(self.dir) + 1) % 4]

    def turn_back(self):
        dirs = ['N', 'E', 'S', 'W']
        self.dir = dirs[(dirs.index(self.dir) + 2) % 4]

    def has_monster_at_position(self, pos=None):
        check = pos if pos is not None else self.pos
        return check in (self.maze_obj.monster_positions or []) and check not in self.defeated_monsters

    def defeat_monster_at_position(self, pos=None):
        check = pos if pos is not None else self.pos
        if self.has_monster_at_position(check):
            self.defeated_monsters.add(check)
            return True
        return False


def execute_tree(node, env: MazeEnv):
    env.reset()
    node.execute(env)
    return env.is_end(), env

# 示例用法
if __name__ == "__main__":

# 5*5 maze test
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
    # initial_direction = "N"
    # gem_positions = [(2, 2), (1, 4)]  # 多个宝石位置

# 10*10 maze test
    maze_grid = [
        [1, 1, 1, 1, 1, 0, 1, 1, 1, 1],
        [1, 0, 0, 0, 1, 0, 1, 0, 0, 1],
        [1, 0, 1, 0, 1, 1, 1, 0, 1, 1],
        [0, 0, 1, 0, 0, 0, 1, 0, 1, 0],
        [1, 1, 1, 1, 1, 0, 1, 1, 1, 1],
        [1, 0, 0, 0, 1, 1, 1, 0, 0, 1],
        [1, 1, 1, 0, 0, 0, 1, 0, 1, 1],
        [1, 0, 1, 1, 1, 1, 1, 0, 1, 0],
        [1, 0, 0, 0, 0, 0, 0, 0, 1, 1],
        [1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
    ]
    start = (0, 0) 
    end = (9, 9)
    initial_direction = "N"
    gem_positions = [(2, 2), (5, 4)]  # 多个宝石位置
    monster_positions = [(2, 1), (6, 3)]  # 多个怪物位置

    maze = Maze(maze_grid, start, end, gem_positions, monster_positions)
    result_5x5 = maze.SolveByBFS(initial_direction)

    if result_5x5:
        actions_5x5, path_5x5 = result_5x5
        maze.DisplaySolution(initial_direction, actions_5x5)

        # ===============
        # 5x5 逻辑程序与执行（与 8x8 用例一致的 AST 构建与验证）
        # ===============
        prog_root_5x5 = LogicAST.build_program_with_inner_while_repeat(path_5x5, start_dir=initial_direction)
        print("=== Logic Program: while (repeat < k) inside while (Not Reach Destination) ===")
        LogicAST.print_tree(prog_root_5x5)

        env5 = MazeEnv(maze, initial_dir=initial_direction)
        success_5x5, executed_env_5x5 = execute_tree(prog_root_5x5, env5)
        print("\n=== Execution Result (5x5) ===")
        print("Reach end?:", success_5x5)
        print("Path length:", len(executed_env_5x5.path))
        print("Gems collected:", len(executed_env_5x5.collected_gems), "/", len(gem_positions))
        print("Monsters defeated:", len(executed_env_5x5.defeated_monsters), "/", len(monster_positions))
    else:
        print("No path found.")

    # ========================
    # 8x8 逻辑程序与执行
    # ========================
    # maze_grid_8 = [
    #     [0, 1, 1, 1, 1, 1, 1, 1],
    #     [0, 1, 0, 0, 0, 0, 1, 1],
    #     [0, 1, 0, 1, 1, 1, 1, 1],
    #     [0, 1, 0, 1, 1, 1, 1, 1],
    #     [0, 1, 0, 1, 1, 1, 1, 1],
    #     [0, 1, 0, 1, 1, 1, 1, 1],
    #     [0, 1, 1, 1, 1, 1, 1, 1],
    #     [0, 1, 1, 1, 1, 1, 1, 1]
    # ]
    # start_8 = (6, 1)
    # end_8 = (1, 6)
    # initial_direction_8 = "N"
    # gem_positions_8 = [(3, 1), (6, 4)]
    # monster_positions_8 = [(6, 3)]

    # maze8 = Maze(maze_grid_8)
    # result_8 = maze8.SolveByBFS(start_8, end_8, gem_positions_8, initial_direction_8)
    # if not result_8:
    #     print("No path found for 8x8 demo.")
    # else:
    #     actions_8, path_8 = result_8
    #     prog_root = LogicAST.build_program_with_inner_while_repeat(path_8, start_dir=initial_direction_8)
    #     print("=== Logic Program: while (repeat < k) inside while (Not Reach Destination) ===")
    #     LogicAST.print_tree(prog_root)

    #     env8 = MazeEnv(maze_grid_8, start_8, end_8, gem_positions_8, monster_positions_8, initial_dir=initial_direction_8)
    #     success_8, executed_env_8 = execute_tree(prog_root, env8)
    #     print("\n=== Execution Result (8x8) ===")
    #     print("Reach end?:", success_8)
    #     print("Path length:", len(executed_env_8.path))
    #     print("Gems collected:", len(executed_env_8.collected_gems), "/", len(gem_positions_8))
    #     print("Monsters defeated:", len(executed_env_8.defeated_monsters), "/", len(monster_positions_8))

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
    # initial_direction_10x10 = "N"

    # maze_10x10 = Maze(maze_grid_10x10)
    # actions_10x10 = maze_10x10.solve_with_orientation(start_10x10, end_10x10, initial_direction_10x10)

    # if actions_10x10:
    #     maze_10x10.DisplaySolution(start_10x10, end_10x10, initial_direction_10x10, actions_10x10)
    # else:
    #     print("No path found in the 10x10 maze.")

    # # 优化后的 15x15 迷宫测试用例
    # maze_grid_15x15 = [
    #     [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
    #     [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1],
    #     [1, 1, 1, 1, 1, 1, 0, 1, 1, 1, 1, 1, 1, 0, 1],
    #     [1, 0, 0, 0, 0, 1, 0, 1, 0, 0, 0, 0, 1, 0, 1],
    #     [1, 0, 1, 1, 0, 1, 1, 1, 0, 1, 1, 0, 1, 0, 1],
    #     [1, 0, 1, 0, 0, 0, 0, 0, 0, 1, 0, 0, 1, 0, 1],
    #     [1, 0, 1, 0, 1, 1, 1, 1, 1, 1, 1, 0, 1, 0, 1],
    #     [1, 0, 1, 0, 1, 0, 0, 0, 0, 0, 1, 0, 1, 0, 1],
    #     [1, 0, 1, 1, 1, 0, 1, 1, 1, 0, 1, 1, 1, 0, 1],
    #     [1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1],
    #     [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1],
    #     [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 1],
    #     [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 0, 1, 0, 1],
    #     [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 0, 1, 0, 1],
    #     [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
    # ]
    # start_15x15 = (0, 0)
    # end_15x15 = (14, 14)
    # initial_direction_15x15 = "N"

    # maze_15x15 = Maze(maze_grid_15x15)
    # actions_15x15 = maze_15x15.solve_with_orientation(start_15x15, end_15x15, initial_direction_15x15)

    # if actions_15x15:
    #     maze_15x15.DisplaySolution(start_15x15, end_15x15, initial_direction_15x15, actions_15x15)
    # else:
    #     print("No path found in the optimized 15x15 maze.")
