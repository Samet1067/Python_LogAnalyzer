import re
from typing import Optional
from datetime import datetime


class LoginParser:
    """
    Klasse die für das Parsen der Log Datei zuständig ist
    """

    def __init__(self, current_year=None):
        self.current_year = current_year if current_year is not None else datetime.now().year

    def parse_line(self, line: str) -> Optional[dict]:
        """
        parsed Zeilen nach folgenden Mustern: Zeitangabe, Login Status, Ip Adresse

        Args:
             line: str bzw eine gelesene Zeile

        Returns:
            Optional[dict]: mit den keys : timestamp, status, user, ip
        """
        # ________ Zeitangabe ______
        if len(line) < 15:
            return None
        raw_timestamp = line[:15]
        try:
            dt = datetime.strptime(
                f"{self.current_year} {raw_timestamp}",
                "%Y %b %d %H:%M:%S"
            )
            dt = self.fix_time(dt)
        except ValueError:
            return None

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
        # \S+ bis zum nächsten leerzeichen. Klammern extrahieren wert

        if match:
            user = match.group(2)
        else:
            return None

        # ______ Ip Adresse ____

        ip_match = re.search(r"from (\d+\.\d+\.\d+\.\d+)", line)
        if ip_match:
            ip = ip_match.group(1)
        else:
            return None

        return {"timestamp": dt,
                "status": status,
                "user": user,
                "ip": ip}

    def parse_file(self, lines: list[str]) -> list[dict]:
        """
        parsed zeilenweise die eingelesenen Zeilen durch die Methode parse_line()

        Args:
            lines: Liste der eingelesenen Zeilen

        Returns:
            list[dict]: Liste der geparseden Zeilen
        """
        lines_list = [parse for line in lines if (parse := self.parse_line(line)) is not None]
        return lines_list

    def fix_time(self, dt):
        """
        Methode die den Jahreswechsel für SSH-Logs ohne Jahr korriegiert

        Args:
            dt: Datetime Objekt

        Returns:
            korriegierte Datetime mit angepasstem Jahr
        """
        if dt.month > datetime.now().month:
            return dt.replace(year=self.current_year - 1)
        return dt.replace(year=self.current_year)
