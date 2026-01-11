import re
import pandas as pd
from typing import Optional


class LoginParser:

    def __init__(self):
        pass

    def read_lines(self, file_path: str) -> list[str]:
        lines = []
        try:
            with open(file_path, "r") as file:
                for line in file:
                    line = line.strip()
                    if line == "":
                        continue
                    else:
                        lines.append(line)
        except FileNotFoundError:
            return lines
            # falls datei nicht gefunden, leere liste zurückgeben

        return lines

    def parse_line(self, line: str) -> Optional[dict]:
        # ________ Zeitangabe ______
        parts = line.split()
        if len(parts) < 3:
            return None
        timestamp = " ".join(parts[:3])

        # ______ Login Status _______
        if "Failed password" in line:
            status = "FAILED"
        elif "Accepted password" in line:
            status = "SUCCESS"
        else:
            return None

        # ________ User Login ________

        user_match = re.search(r"for (?:invalid user )?(\S+)", line)
        # re.search ist für irgendwo in der zeile und re.match für am anfang
        # \S+ bis zum nächsten leerzeichen. Klammern extrahieren wert

        if not user_match:
            return None
        user = user_match.group(1)
        # group(0) wäre hier vor den klammern und group(1) die klammern


        # ______ Ip Adresse _____

        ip_match = re.search(r"from (\d+\.\d+\.\d+\.\d+)", line)
        if not ip_match:
            return None
        ip = ip_match.group(1)

        return {"timestamp": timestamp,
                "status": status,
                "user": user,
                "ip": ip}

    def parse_file(self, lines: list[str]) -> pd.DataFrame:
        lines_list = [parse for line in lines if (parse := self.parse_line(line)) is not None]
        return pd.DataFrame(lines_list)


if __name__ == "__main__":
    parser = LoginParser()

    test_lines = [
        "Dec 10 09:17:48 LabSZ sshd[24620]: Failed password for invalid user ted from 187.141.143.180 port 59333 ssh2",
        "Jan  7 17:22:01 LabSZ sshd[30291]: Accepted password for jmzhu from 183.11.69.89 port 13513 ssh2",
        "this line should be ignored"
    ]

    df = parser.parse_file(test_lines)

    print(df)