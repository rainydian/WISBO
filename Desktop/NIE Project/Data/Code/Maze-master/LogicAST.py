from typing import Tuple


# ==================================
# AST 节点与条件系统（与环境解耦）
# ==================================
class Node:
    def __init__(self, child=None):
        self.children = [child]

    def execute(self, env):
        raise NotImplementedError


class MoveForward(Node):
    def execute(self, env):
        env.move_forward()
        if self.children[0] is not None:
            self.children[0].execute(env)


class TurnLeft(Node):
    def execute(self, env):
        env.turn_left()
        if self.children[0] is not None:
            self.children[0].execute(env)


class TurnRight(Node):
    def execute(self, env):
        env.turn_right()
        if self.children[0] is not None:
            self.children[0].execute(env)


class TurnBack(Node):
    def execute(self, env):
        env.turn_back()
        if self.children[0] is not None:
            self.children[0].execute(env)


class AttackNode(Node):
    def execute(self, env):
        dx, dy = env._dir_to_delta()
        front = (env.pos[0] + dx, env.pos[1] + dy)
        env.defeat_monster_at_position(front)
        if self.children[0] is not None:
            self.children[0].execute(env)


# --- 条件定义 ---
class Cond:
    pass


class Not(Cond):
    def __init__(self, x: 'Cond'):
        self.x = x


class And(Cond):
    def __init__(self, a: 'Cond', b: 'Cond'):
        self.a = a
        self.b = b


class Or(Cond):
    def __init__(self, a: 'Cond', b: 'Cond'):
        self.a = a
        self.b = b


class NotReachDestination(Cond):
    pass


class EnemyInFront(Cond):
    pass


class CanMoveForward(Cond):
    pass


class RepeatLessThan(Cond):
    """表示: repeat < k；由 while 局部计数器评估"""

    def __init__(self, k: int):
        self.k = k


class LogicAST:
    @staticmethod
    def eval_cond(env, cond: Cond, ctx: dict):
        if isinstance(cond, NotReachDestination):
            return env.pos != env.end
        if isinstance(cond, EnemyInFront):
            dx, dy = env._dir_to_delta()
            front = (env.pos[0] + dx, env.pos[1] + dy)
            return env.has_monster_at_position(front)
        if isinstance(cond, CanMoveForward):
            return env.can_move()
        if isinstance(cond, RepeatLessThan):
            return ctx.get("repeat", 0) < cond.k
        if isinstance(cond, Not):
            return not LogicAST.eval_cond(env, cond.x, ctx)
        if isinstance(cond, And):
            return LogicAST.eval_cond(env, cond.a, ctx) and LogicAST.eval_cond(env, cond.b, ctx)
        if isinstance(cond, Or):
            return LogicAST.eval_cond(env, cond.a, ctx) or LogicAST.eval_cond(env, cond.b, ctx)
        raise ValueError("Unknown condition")

    # ========================
    # AST 构建工具
    # ========================
    @staticmethod
    def direction_from_to(p1: Tuple[int, int], p2: Tuple[int, int]):
        dx, dy = p2[0] - p1[0], p2[1] - p1[1]
        if dx == -1 and dy == 0:
            return 'N'
        if dx == 1 and dy == 0:
            return 'S'
        if dx == 0 and dy == 1:
            return 'E'
        if dx == 0 and dy == -1:
            return 'W'
        raise ValueError("Non-adjacent step")

    @staticmethod
    def get_turn_action(cur: str, tgt: str):
        dirs = ['N', 'E', 'S', 'W']
        ci = dirs.index(cur)
        ti = dirs.index(tgt)
        diff = (ti - ci) % 4
        if diff == 0:
            return None
        if diff == 1:
            return TurnRight
        if diff == 2:
            return TurnBack
        if diff == 3:
            return TurnLeft
        raise ValueError("Invalid turn")

    @staticmethod
    def guarded_forward_body():
        # if Enemy in front { Attack }
        # if Can Move Forword { Move Forward } else { Turn Back }
        attack_then = AttackNode()
        move_if = IfNode(CanMoveForward(), then_child=MoveForward(), else_child=TurnBack())
        attack_then.children = [move_if]
        return IfNode(EnemyInFront(), then_child=attack_then, else_child=move_if)

    @staticmethod
    def build_program_with_inner_while_repeat(path, start_dir='S'):
        """
        对每段相同方向的直行（重复 k 次）：
            先转向该方向；
            while (repeat < k): { guarded_forward_body }
        外层包一层 while (Not Reach Destination)。
        """
        if not path or len(path) < 2:
            return WhileNode(NotReachDestination(), None)

        dirs = [LogicAST.direction_from_to(path[i - 1], path[i]) for i in range(1, len(path))]
        runs = []
        cur, k = dirs[0], 1
        for d in dirs[1:]:
            if d == cur:
                k += 1
            else:
                runs.append((cur, k))
                cur, k = d, 1
        runs.append((cur, k))

        blocks = []
        facing = start_dir
        for d, k in runs:
            turn_cls = LogicAST.get_turn_action(facing, d)
            if turn_cls:
                blocks.append(turn_cls())
                facing = d
            loop = WhileNode(RepeatLessThan(k), LogicAST.guarded_forward_body(), None)
            blocks.append(loop)

        for i in range(len(blocks) - 1):
            if isinstance(blocks[i], WhileNode):
                blocks[i].children[1] = blocks[i + 1]
            else:
                blocks[i].children = [blocks[i + 1]]
        if isinstance(blocks[-1], WhileNode):
            blocks[-1].children[1] = None
        else:
            blocks[-1].children = [None]

        core = blocks[0] if blocks else None
        return WhileNode(NotReachDestination(), core)

    # ========================
    # 打印与渲染
    # ========================
    @staticmethod
    def cond_to_text(cond: Cond):
        if isinstance(cond, NotReachDestination):
            return "Not Reach Destination"
        if isinstance(cond, EnemyInFront):
            return "Enemy in front"
        if isinstance(cond, CanMoveForward):
            return "Can Move Forword"
        if isinstance(cond, RepeatLessThan):
            return f"repeat < {cond.k}"
        if isinstance(cond, Not):
            return f"Not ({LogicAST.cond_to_text(cond.x)})"
        if isinstance(cond, And):
            return f"({LogicAST.cond_to_text(cond.a)}) And ({LogicAST.cond_to_text(cond.b)})"
        if isinstance(cond, Or):
            return f"({LogicAST.cond_to_text(cond.a)}) Or ({LogicAST.cond_to_text(cond.b)})"
        return str(cond)

    @staticmethod
    def print_tree(node, indent=0):
        prefix = "    " * indent
        if node is None:
            print(prefix + "None")
            return
        if isinstance(node, WhileNode):
            print(prefix + f"while ({LogicAST.cond_to_text(node.cond)}):")
            if node.children and node.children[0] is not None:
                LogicAST.print_tree(node.children[0], indent + 1)
            if len(node.children) > 1 and node.children[1] is not None:
                LogicAST.print_tree(node.children[1], indent)
            return
        if isinstance(node, IfNode):
            print(prefix + f"if {LogicAST.cond_to_text(node.cond)}:")
            LogicAST.print_tree(node.children[0], indent + 1)
            if len(node.children) > 1 and node.children[1] is not None:
                print(prefix + "else:")
                LogicAST.print_tree(node.children[1], indent + 1)
            return
        if isinstance(node, MoveForward):
            print(prefix + "Move Forward")
        elif isinstance(node, TurnLeft):
            print(prefix + "Turn Left")
        elif isinstance(node, TurnRight):
            print(prefix + "Turn Right")
        elif isinstance(node, TurnBack):
            print(prefix + "Turn Back")
        elif isinstance(node, AttackNode):
            print(prefix + "Attack")
        if node.children and node.children[0] is not None:
            LogicAST.print_tree(node.children[0], indent)

    @staticmethod
    def render_tree_to_lines(node, indent=0, lines=None):
        if lines is None:
            lines = []
        prefix = "    " * indent
        if node is None:
            lines.append(prefix + "None")
            return lines
        if isinstance(node, WhileNode):
            lines.append(prefix + f"while ({LogicAST.cond_to_text(node.cond)}):")
            if node.children and node.children[0] is not None:
                LogicAST.render_tree_to_lines(node.children[0], indent + 1, lines)
            if len(node.children) > 1 and node.children[1] is not None:
                LogicAST.render_tree_to_lines(node.children[1], indent, lines)
            return lines
        if isinstance(node, IfNode):
            lines.append(prefix + f"if {LogicAST.cond_to_text(node.cond)}:")
            LogicAST.render_tree_to_lines(node.children[0], indent + 1, lines)
            if len(node.children) > 1 and node.children[1] is not None:
                lines.append(prefix + "else:")
                LogicAST.render_tree_to_lines(node.children[1], indent + 1, lines)
            return lines
        if isinstance(node, MoveForward):
            lines.append(prefix + "Move Forward")
        elif isinstance(node, TurnLeft):
            lines.append(prefix + "Turn Left")
        elif isinstance(node, TurnRight):
            lines.append(prefix + "Turn Right")
        elif isinstance(node, TurnBack):
            lines.append(prefix + "Turn Back")
        elif isinstance(node, AttackNode):
            lines.append(prefix + "Attack")
        if node.children and node.children[0] is not None:
            LogicAST.render_tree_to_lines(node.children[0], indent, lines)
        return lines


class IfNode(Node):
    def __init__(self, cond: Cond, then_child=None, else_child=None):
        self.cond = cond
        self.children = [then_child, else_child]

    def execute(self, env):
        ctx = {}
        if LogicAST.eval_cond(env, self.cond, ctx):
            if self.children[0] is not None:
                self.children[0].execute(env)
        else:
            if len(self.children) > 1 and self.children[1] is not None:
                self.children[1].execute(env)


class WhileNode(Node):
    """
    通用 while，条件可由 {Not, And, Or, NotReachDestination, EnemyInFront, CanMoveForward, RepeatLessThan} 组成。
    若条件树使用 RepeatLessThan(k)，本节点维护局部计数器 repeat，自 0 起每次循环体后自增。
    children[0] = 循环体；children[1] = 循环后的下一节点
    """

    def __init__(self, cond: Cond, body=None, next_node=None):
        self.cond = cond
        self.children = [body, next_node]

    def execute(self, env):
        guard = 100000
        repeat_counter = 0
        while guard > 0 and LogicAST.eval_cond(env, self.cond, {"repeat": repeat_counter}):
            guard -= 1
            if self.children[0] is not None:
                self.children[0].execute(env)
            else:
                break
            repeat_counter += 1
        if len(self.children) > 1 and self.children[1] is not None:
            self.children[1].execute(env)



