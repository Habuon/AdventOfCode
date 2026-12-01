import requests
import time
from abc import ABC, abstractmethod

import math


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
            f"https://adventofcode.com/2026/day/{self.day}/input"
        )
        result = resp.content.decode()
        result = self.process_input(result)
        return result

    def submit_answer(self, level, answer):
        while True:
            resp = self.session.post(
                f"https://adventofcode.com/2026/day/{self.day}/answer",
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
        print(
            f"[*] First star result: {first_answer} ... "
            f"{'correct' if correct else 'incorrect'}"
        )
        if not correct:
            return False

        time.sleep(10)

        second_answer = self.second_star(inp)
        correct = self.submit_answer(level=2, answer=second_answer)
        print(
            f"[*] Second star result: {second_answer} ... "
            f"{'correct' if correct else 'incorrect'}"
        )

        return correct


class Solution(AocMeta):

    def process_input(self, inp: str) -> dict:
        freq = dict()

        for line in inp.splitlines():
            line = int(line.strip())
            freq[line] = freq.setdefault(line, 0) + 1

        return freq

    def first_star(self, inp):
        sorted_keys = sorted(inp.keys(), key=lambda x: inp.get(x), reverse=True)

        result = math.prod(sorted_keys[:3])
        return result

    def second_star(self, inp):
        sorted_keys = sorted(inp.keys(), key=lambda x: inp.get(x), reverse=False)

        result = math.prod(sorted_keys[:3])
        return result

def main():
    day = "1"
    cookies = {"session": "<SESSION_ID>"}

    solution = Solution(day=day, cookies=cookies)

    with Clock():
        solution.run()


if __name__ == "__main__":
    main()