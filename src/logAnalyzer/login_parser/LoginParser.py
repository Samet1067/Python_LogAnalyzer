import re
import pandas as pd
from typing import Optional


class LoginParser:

    def __int__(self):
        pass

    def read_lines(self, file_path: str) -> list[str]: # braucht du nicht weil wir in main read() benutzen
        # -> heißt gibt folgenden typ zurück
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
        if len(line) < 19:
            return None
        timestamp = line[:19]

        # ______ Login Status _______
        if "LOGIN_FAILED" in line:
            status = "FAILED"
        elif "LOGIN_SUCCESS" in line:
            status = "SUCCESS"
        else:
            return None

        # ________ User Login ________

        match = re.search("user=(\S+)", line)
        # re.search ist für irgendwo in der zeile und re.match für am anfang
        # \S+ bis zum nächsten leerzeichen. Klammern extrahieren wert

        if match:
            user = match.group(1)
            # group(0) wäre hier vor den klammern und group(1) die klammern
        else:
            return None

        # ______ Ip Adresse _____

        ip_match = re.search("ip=(\d+\.\d+\.\d+\.\d+)", line)
        if ip_match:
            ip = ip_match.group(1)
        else:
            return None

        return {"timestamp": timestamp,
                "status": status,
                "user": user,
                "ip": ip}

    def parse_file(self, lines: list[str]) -> pd.DataFrame:
        lines_list = [parse for line in lines if (parse := self.parse_line(line)) is not None]
        return pd.DataFrame(lines_list)
