import requests
import time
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
        program = inp.strip()
        return {"program": list(program)}

    
    def compute_distance(self, program):
        distance = 0
        last_delta = 0
        overflow = False

        for step in program:
            delta = "roygbv".index(step)
            overflow = (delta - last_delta) % 6
            if overflow == 0:
                overflow = 6

            distance += overflow
            last_delta = delta

        return distance

    def first_star(self, inp):
        
        return self.compute_distance(inp["program"])

    def second_star(self, inp):
        distance = 0

        program = inp["program"]
        counts = dict()
        last_char = "r"

        for step in program:
            counts[step] = counts.setdefault(step, 0) + 1

        if counts["r"] != 0:
            distance += 6 * (counts["r"])
        
        for char in reversed("oygbv"):

            if counts.get(char, 0) != 0:
                distance += ("roygbv".index(char) - "roygbv".index(last_char)) % 6
                distance += 6 * (counts[char] - 1)
                last_char = char
        
        return distance


def main():
    day = "2"
    cookies = {"session": "<SESSION_ID>"}

    solution = Solution(day=day, cookies=cookies)

    with Clock():
        solution.run()


if __name__ == "__main__":
    main()