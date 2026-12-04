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
#         inp = self.process_input("""rro??
# ?g
# ?g???
# ??r?????
# ??g?
# ??
# yy?v?o
# ???v
# b?g??
# ?y??v?or
# ????r?o
# ??
# ?????
# ?r??v?r
# """)

        # first_answer = self.first_star(inp)
        # print(first_answer)
        # correct = self.submit_answer(level=1, answer=first_answer)
        # print(f"[*] First star result: {first_answer} ... {'correct' if correct else 'incorrect'}")
        #
        # if not correct:
        #     return False

        # time.sleep(10)

        second_answer = self.second_star(inp)
        print(second_answer)
        correct = self.submit_answer(level=2, answer=second_answer)
        print(f"[*] Second star result: {second_answer} ... {'correct' if correct else 'incorrect'}")

        # return correct


class Solution(AocMeta):

    def process_input(self, inp: str) -> dict:
        barcodes = []
        for row in inp.splitlines():
            barcodes.append(row.strip())
        return {"barcodes": barcodes}

    def _is_repeating(self, substring, string):
        def compare(string1, string2):
            if len(string1) >= len(string2):
                string1 = string1[: len(string2)]

            for index in range(len(string1)):
                if string1[index] == "?" or string2[index] == "?":
                    continue
                if string1[index] != string2[index]:
                    return False
            return True

        def update(string1, string2):
            if len(string1) >= len(string2):
                string1 = string1[: len(string2)]
            result = []
            for i in range(len(string1)):
                if string1[i] == "?":
                    result.append(string2[i])
                else:
                    result.append(string1[i])
            return "".join(result)

        if len(substring) == 0:
            return False

        for index in range(0, len(string), len(substring)):
            part_to_compare = string[index: ]
            same = compare(substring, part_to_compare)
            if not same:
                return False
            else:
                substring = update(substring, part_to_compare)
        return True
    
    def _find_smallest(self, barcode):
        last = None
        for i in reversed(range(len(barcode) + 1)):
            substring = barcode[: i]
            is_repeating = self._is_repeating(str(substring), str(barcode))
            if is_repeating:
                last = i
        return last

            
    def first_star(self, inp):
        barcodes = inp.get("barcodes", [])
        all_smallest = []
        for barcode in barcodes:
            smallest = self._find_smallest(barcode)
            all_smallest.append(smallest)
        return sum(all_smallest)

    def second_star(self, inp):
        barcodes = inp.get("barcodes", [])
        barcodes = ["".join(barcodes)]
        all_smallest = []
        for barcode in barcodes:
            smallest = self._find_smallest(barcode)
            all_smallest.append(smallest)
        return sum(all_smallest)


def main():
    day = "4"
    cookies = {"session": "<SESSION_ID>"}

    solution = Solution(day=day, cookies=cookies)

    with Clock():
        solution.run()


if __name__ == "__main__":
    main()