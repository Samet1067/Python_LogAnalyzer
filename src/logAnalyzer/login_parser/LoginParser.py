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
        if len(line) < 15:
            return None
        timestamp = line[:15]  #changed to 15 as format of logs is Jan 12 16:32:10

        # ______ Login Status _______
        if "Failed password" in line:
            status = "FAILED"
        elif "Accepted password" in line:
            status = "SUCCESS"
        else:
            return None

        # ________ User Login ________

        match = re.search(r"(Failed password for invalid user) (\S+)", line)
        # re.search ist für irgendwo in der zeile und re.match für am anfang
        #\S+ bis zum nächsten leerzeichen. Klammern extrahieren wert

        if match:
            user = match.group(2)
        else:
            return None

        # ______ Ip Adresse _____

        ip_match = re.search(r"from (\d+\.\d+\.\d+\.\d+)", line)
        if ip_match:
            ip = ip_match.group(1)
        else:
            return None

        return {"timestamp": timestamp,
                "status": status,
                "user": user,
                "ip": ip}

    def parse_file(self, lines: list[str]) -> list[dict]:
        lines_list = [parse for line in lines if (parse := self.parse_line(line)) is not None]
        return lines_list
