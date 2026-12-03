import requests
import time
import math
from abc import ABC, abstractmethod

YEAR = 2026


class Clock:
    def __init__(self):
        self.start_time = 0

    def __enter__(self):
        self.start_time = time.time()
        return self

    def __exit__(self, *args, **kwargs):
        stop_time = time.time()
        elapsed = int(stop_time - self.start_time)
        print(
            f"[i] Took {elapsed // 60} min. "
            f"and {elapsed % 60}s in total"
        )


class AocMeta(ABC):

    def __init__(self, day, cookies):
        self.session = requests.Session()
        self.day = day

        requests.utils.add_dict_to_cookiejar(
            self.session.cookies, cookies
        )

    @abstractmethod
    def process_input(self, inp: str) -> dict:
        ...

    @abstractmethod
    def first_star(self, inp):
        ...

    @abstractmethod
    def second_star(self, inp):
        ...

    def get_input(self) -> dict:
        if self.session is None:
            raise ValueError("Improperly initialized")

        resp = self.session.get(
            f"https://adventofcode.com/{YEAR}/day/{self.day}/input"
        )
        result = resp.content.decode()
        result = self.process_input(result)
        return result

    def submit_answer(self, level, answer):
        while True:
            resp = self.session.post(
                f"https://adventofcode.com/{YEAR}/day/{self.day}/answer",
                data={"level": level, "answer": answer}
            )

            content = resp.content.decode()

            if "That's not the right answer" in content:
                return False

            if "You gave an answer too recently" in content:
                print("[*] Response sent too soon after each other")
                time.sleep(30)
                continue

            return True

    def run(self):
        inp = self.get_input()

        first_answer = self.first_star(inp)
        correct = self.submit_answer(level=1, answer=first_answer)
        print(f"[*] First star result: {first_answer} ... {'correct' if correct else 'incorrect'}")
        
        if not correct:
            return False

        time.sleep(10)

        second_answer = self.second_star(inp)
        correct = self.submit_answer(level=2, answer=second_answer)
        print(f"[*] Second star result: {second_answer} ... {'correct' if correct else 'incorrect'}")

        return correct


class Solution(AocMeta):

    def process_input(self, inp: str) -> dict:
        result = []
        for row in inp.splitlines():
            result.append(list(row.strip()))
        return {"tree_map": result}

    def _check_square(self, start_row, start_col, tree_map, size):
        result = True
        try:
            result = result and tree_map[start_row][start_col] == "#"
            result = result and tree_map[start_row + size][start_col] == "#"
            result = result and tree_map[start_row][start_col + size] == "#"
            result = result and tree_map[start_row + size][start_col + size] == "#"
        except IndexError:
            return False

        return result
    
    def _check_square2(self, start_row, start_col, tree_map, distance_row, distance_col):
        result = True

        try:
            target_row = start_row + distance_row
            target_col = start_col + distance_col

            if target_col - distance_row < 0 or start_col - distance_row < 0:
                return False

            result = result and tree_map[start_row][start_col] == "#"
            result = result and tree_map[target_row][target_col] == "#"
            result = result and tree_map[target_row + distance_col][target_col - distance_row] == "#"
            result = result and tree_map[start_row + distance_col][start_col - distance_row] == "#"
        except IndexError:
            return False

        return result

    def _find_square(self, start_row, start_col, tree_map):
        result = set()

        for row_number in range(start_row + 1, len(tree_map)):
            if tree_map[row_number][start_col] == "#":
                size = row_number - start_row
                is_square = self._check_square(start_row=start_row, start_col=start_col, tree_map=tree_map, size=size)
                if is_square:
                    result.add((start_row, start_col, size))

        return result
            
    def first_star(self, inp):
        tree_map = inp.get("tree_map", [])
        resulting_squares = set()

        for row_number in range(len(tree_map)):
            for col_number in range(len(tree_map[row_number])):
                resulting_squares = resulting_squares.union(self._find_square(start_row=row_number, start_col=col_number, tree_map=tree_map)) 
        
        return len(resulting_squares)

    def second_star(self, inp):
        tree_map = inp.get("tree_map", [])

        all_trees = [(row, col) for row in range(len(tree_map)) for col in range(len(tree_map[row])) if tree_map[row][col] == "#"]
        result = set()
        for tree in all_trees:
            for next_tree in all_trees:
                if tree == next_tree:
                    continue

                distance_row, distance_col = abs(tree[0] - next_tree[0]), abs(tree[1] - next_tree[1])
                is_square = self._check_square2(tree[0], tree[1], tree_map, distance_row, distance_col)
                if is_square:

                    target_row = tree[0] + distance_row
                    target_col = tree[1] + distance_col


                    points = sorted([(tree[0], tree[1]),
                                     (target_row, target_col),
                                     (target_row + distance_col, target_col - distance_row), 
                                     (tree[0] + distance_col, tree[1] - distance_row)])

                    result.add(tuple(points))

        return len(result)


def main():
    day = "3"
    cookies = {"session": "<SESSION_ID>"}

    solution = Solution(day=day, cookies=cookies)

    with Clock():
        solution.run()


if __name__ == "__main__":
    main()