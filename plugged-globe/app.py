"""monika-python placeholder: Global Pulse earth-traffic globe (self-contained).
Single file, no tmpfiles / no external asset fetch at startup.
- index.html is embedded gzip+base64 (texture URL swapped to jsdelivr CDN,
  three.js still loads from cdnjs, visitor geo via ipapi.co - same as Uppcoder build).
- /api/visits + /api/visit keep the live counters/feed working (in-memory).
Deploy: replace the server's app.py with this file, then Restart the server.
Port comes from SERVER_PORT / PORT env, default 10456 (new monika-python).
"""
import base64, gzip, json, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import os

PORT = int(os.environ.get("SERVER_PORT") or os.environ.get("PORT") or "10456")
_PAYLOAD = (
    "H4sIADwUEmsC/807/XPcxnW/+69A6GkOIAEcgOMdj3cEU33a7tC2Kil2PByNZw9Y8EDhABTAHXlmOOOkVTz+SORME2sa23XS1krS"
    "OrIyTWLHnzP9Uzo6Uvov+t7u4ut4lOR2OhNRvAN237597+373F1ufOv88+euvnTpgjTMRsHmExv4JQUk3LGXXhlq555bwjZKXPga"
    "0YxIzpAkKc3spXHmad2lvDkkI2ovTXy6F0dJtiQ5UZjREMD2fDcb2i6d+A7V2Isq+aGf+STQUocE1DZVaUT2/dF4VDaMU5qwNzKA"
    "hjDCeTI/C+jm7L27x2///f1/eP3o7ZvSf30iPRVEAxJIl8ZBSjeaHOaJjTSb4rckLUsHgD3Z8cOe0Zdi4rp+uIOPg2hfS/1X8G0Q"
    "JS5MBy196RDGoAjUQeROYeyQ+jvDrGcaxl/1pWhCEy+I9npD33VpCEiIc30nicah23vSWDXWDK8PnAdR0nvS9ei65/UBnSR5IAzN"
    "IyM/mPaWLsGUF0G+0pVzS+rSs76TRGnkZdJL5GnqL6npNM3oSBv7akrCVAM5+B4n68nUoSEFmuIoBflFYc/z96nbB3HCgiBPFSiH"
    "hBOSAnAWjZ2hRhw2IIxC2pdcP40DMu0Ngsi5zkfpMQlpsAD3K5ofunQfBFDjNtkZELmrmqtqy1D1dlvhjHJJ9sx4X0qjwHclBmea"
    "hmp2DNVqt1XdAlgBpyXE9cdpz1yN98V4mMFNoljz/CADRNIgGCdyN95XyrUzLcDOhgCxPmhZotEJqFoquGNCQI1lzMccuxRQLxOP"
    "JcDQBBi2OKAJtGdZHDJDnGlMHJyOtTGYPa4Ka4ZREivEEfghJYm2gwwBKfK64dId9ck11215jvokaQ9W8dszyMBzhKwA3+C6n2kl"
    "Gs0J/LiX0f2sKutqK9etLAHNiEkCM1W5iQtV15DvVkE4Y8408V0oZ9cbGLR7glezEE+akSytCTDhdsCecwXyAgpvOwRgOtiORGok"
    "8HfCHighYK5h08PxqC5vc5Fscxq58OoYwB3UMJjGAqYqMli0oCWTHqWoJFXOGL8Ge2S+qme1uvgCDkoTrmB1dTJc4ApKjEOrTuOp"
    "WiXo5tpR0D2Isiwa9Tp1MgMfkAZ+CkjRtQldn58ltxFgQDIKMxMY0Spdkg5pbpZWxSzN3IQFUc6aC/IEKQz9jDKycc69hMQLeGfr"
    "XrTSABQ29dM58nHl5pa2uvQdI3dgXhRlyGxpsTkDqw9R6Y7X9Zz1h6x25sc51jY68xwp11w0KS9KRty4ApLR78kawCm1CVuVCWmH"
    "ermDn/eM4PBAuKsg17Vu6e74QCH7tmqZJsjeAveplCbF13WR1AsmKoL0PNfsdHjfX4+o6xNJRlXlurtmgXkoB4xCtgwHc9Mc8i7h"
    "C2tKW6hf4V1O2p3oZrZ5wN2AUdXCLjrqE5DMD5w6Fy7+IjIPn9hoiqC+0RT5CIZo+HL9ieS79hILfEubG01o2HyCtzsBSVN7iUW3"
    "JQaFY5cwM9gYmrVkAtCarD3efGrr+bNntqRL3926cgFzjNmN3wDY0R9/8OC1m7M7/3x060+zmx/f//WPZm+9s9GMkaKHTsnY5nMi"
    "XBUKRJHDXI0yEixtGhxZFQi83tLm8R8+vn/nV/fvfP3g1h0Bwmd9FFaXTE/Heu/zN45uffiNsZ4DVc8Sn6anY75/+0fH774ze/fL"
    "2Z0/1TA/Qliop2J9rE0h7Dd+c/TqD2B9LNY+DgrALXCIsOKBv3n8u9dnX904/uije5++eu/LHwNHszv/8t+v3ob/G03o32iOg0fP"
    "Dcq3tHn05js4460373/5EVv9m28dvfVa8+jzX9z/8s7xF789+tlX2Hz8wz/PPvjJ7NMfzm68Ds/H7705e/vHs9/dytlcPAUYcEVF"
    "Uyfx40xKEwcUM8vitNdsOm64m+pOEI1dL4AgrzvRqEl2yT6wMUib2TChVN9Nm4lpdcXbyA+hBfFyhJs55s0nZG8cstxPZo5gQhLp"
    "smSDWbIkBl95vmhLId2Trj59+cIF/Qq2yEoO4EBqn5AaxCWapDEFvBN6jvXKqxam9SFNXkTX02SPTzPPrkqQz7cMwwCEgDGnR/L8"
    "7DwsHwkdKgsn1WxCELxOpXScUCkbUvCDUUClHUjxKcKnqoTVRUJ8kJkDnIcpEAXhZRTBAFdgY6iQ8AFJkbFWnrAlNBsnYYVMaUOq"
    "ECp9h49YluRKa7MEV6DLAI8u9Rhgn7mlQkbIDMxWYwtBuPj0PLHWIVeXDVVahV8xigsG0UBKB4GCJjVhv0gHT21dFj3yAQmxdvJJ"
    "CqFqTFWJBPGQsOdDNl+OAye6Av5VLhlQq+yeAL4EGX9wmQCR8rMkG6JWybxuK3tgMfW1tsLGupEzHkGap+/Q7EJA8fHs9BlXbjCN"
    "aig6iWNAf27oB65cTORGIwHM2YY1B2klnk8DF17n9JWLJbTNtmHg4qc2yuViEJGsZZ1JEjKVw+WWkpdZiYzgvm30/Y2w76+sCCRC"
    "ujZUIoAG6lHGIER6oEZWltnbpWeWQYdj0UecKJWt5RqcZoqJJKRk219uXbMTDpKCrOKhwIRDQVv6OdSKWcBhV1ztshajwBdEwaY7"
    "LASxY5dqcXbseTR5ikZQfydT0DVpB1fxTAaOeTDOqNzIVa6hSvPDSigAUluKmImtnA7hW67YOhZZqbxTRcLbgFKoTkkgH/B0xNjn"
    "Kbgq8biud/gTTEbDMeFlJYE6/VDhEx4qcqn73Mqriv8UZFQxMlaSxYAKxYGaC4x4z4ePlAaeNoygdnZZOooeRMZNCKjMgFSwkj0y"
    "TaWJn/qDgCpiToYA2KhN+yxNh5eGUbhT8iflDLZabWMNjC4d+iFgTqF4NaTDwlVyguaRVYR5JR6CFRSLdlmV2h38VdSCFoaM8ck4"
    "Zs2srcRylTO4FRGwKVnRwRzA7CoBBKKBSwN/kughzZphPOKBQmNom3SfjOKANv3RTpOh16DMphrUHyAafTfeaajcnnJTzJSDgjx9"
    "RGLgECrPooUJh/u1fY/9Uyq96KDT78YuCBPHgZ+CjI5PAPky9UCMripVzF5qLkugJgEm1Vzw6CFg8ZabTNR87T0CKihBxZ35zhiC"
    "RBqxiJEyAYNfI24q4b6ANKAeRodcKVBW6WmOZjSnCltA3FmS+s5JVW+5HXfQVqVKMS4ccoSlRzbtGbrZPZxzTQGxtbU2VClkw+bf"
    "K+Dbal4qzlJ7+1q/HBKBO4PPDbvVYQ8r9qqCUHo8Bt0KgqvRC3JAVOjRzC64t8vLpm4YplI4q1KZ6pzJpzsTXM2LSTQSxg+zKbhL"
    "lyk1l1SSaNk4N1JnbeQPiziz6qwRGLeO0MTasMVDzp5V589CBq3/L+6sk+zNO6e9b2LXQKTZKY2bIa1AD9FwS53KZUQT0FLe2WvA"
    "tFOooqDVaUmT5/rSJPIh0wG1RxuZPIfkQMEKqQDEeP4EGBN/H7IU/oohIXj5kogCAB8n0S5lSs8hl0cRuIkXfLon3mGuVTkPGyoI"
    "GlAcCm8Ay52QHQzcj0ehh0Fa8nHaaE829E5H0iBnyOTJcyobAm2Gir84D8i/xQphoPgizHOO2b0tMYoMvdUGyA5CMmhg0a9SBn4r"
    "ZCUnl+8ZqD8xNz0rmjEMuVR0ngW3cgVeF5muS+Ns+GICxTcPVKAEc+4YFYGrxaJYeWY0wP2/LcyvwBkSMhi44NwMvStyJpZwj8Oa"
    "Kp33E74oJMgHci+KyZaBMoER9fwRUloVt28szKorlADgXJadm0+G5hOqUlLxdvEQV0deNzToL7KgJnMi4EszzPllGLUCLbXuWjpd"
    "MvICsBElLVmrZTR+LSsCrLDUtWzILxvqI3gShCN4tpAb47lnrj5z4QoQt83o2G7c+/SNoz9+0lBbpm61QDCmvrqmmtfU7cbsrVv3"
    "PvsIetb1dRCZ2dEh72Y9D27/09GnHzdUy9JbFvSs6uaaarAxN+/CMOhp6wbH1mY9xWTvcZRtvdNVTcDcWc9RvjO7+zPoWcMRptXR"
    "17sc5dE7d2dv/HL2/q8aoL6gy6bR0rsWH3X07hf37wLxZktfAw03DL1tVKZ78O4NGHr/q68aqtbRLRMgOqBOgtTffXDvz3dh7Lpu"
    "dNU1S++KCe9//e9Hb77HeAA1acOnYO7+T/7j6J2Pj3/90wa2woRAbIdRkrP3xe2jn9+GXmDbVDUIYi0hyk/+8ODznzTU1a7e7agW"
    "Y4PR/58/n924O7vx5vHtmzAMBphqF0XD5nvw249mX33y4LW3YKChQ5WoAZtV/mZfvHr8JUi7BZ5gla3gKh95/Nnt46/vzn50A+id"
    "/RIkp4FAUee7YBQ5yJcAxTCvAa1rq7phCmL/7RfACHxCZ0vvtKFzXW91K/Pef+N9XJJ//BAgTJSb1gVJtMR6/eHdo/dfP/7gT0DX"
    "Kk6nmWYXKeMc3/r1g9d+Ovv979lSr61BL2gR8MbX5L1/vff1+4wnzQKfBoNXO4i5lPHRD1+f3f0C+lugBqApIGsrJ/zDD0GUIFDs"
    "ZQttAluwTsY1GHwtz34wwUBnmkrywN/ZoQlYLJRbpJLbIghGKZqipVxDC+KGo0P4vUCcYZkBOdUU6BuEOVARFc92DCV3xPWRp6RO"
    "fPv3MA+2o9K3OVE8FRHf2QZ5SM62dS2P+a1yAB4PnicZ0ZkcbMnhHaWbHoFbLAXAM4mRqDlyGWJGCAnHgAYpZiQQuHYjJjafplUX"
    "ilsSWwgm44iKqJyJXdTADmScGRWVrdzgx28NpGKi8yNQq91hb/wYwe6s9ktE2b4NPVBHn8Nj031AYLmNfEM+29dxs9RudAxDauHW"
    "/iPPEIuTw0aJA/GewbMZu8EPZxr9oh0WiuIZlt0Y+a4b0MqwFIJ9tMfCsd1ge9dgvfijrysCAwc5G4wTu1uh2Q+CK7hjazeepMRr"
    "eZ4Axw6sYJg4wU121ZallMKA1kqVe44JUhQ8sjOpAKaxXdVMjNryfEOpfFC24CHa40T9QjPTWGcn0iLmqmuo70ot+qVxdRuIa5P9"
    "eNbme/K3nO3WNUXgqnFWKp2zbVwr6XksU1nPGSgNIo2VviCPWwM2lOZQKDtJnHPjZEJlsoU5A9nCpGHAngfwXNH+CbH59AySAV6G"
    "SD4ZiGY2aMCbS9ZAv+wJwe1N3GJkpE0Gij4aB5kfB9MreOSfQMLXroxhI/LdvasRDhCOwHf1Mgc+geWytCK5y5g8KqdkLH87Ji6r"
    "IM/SV3yaMM5bUJqoiBp5qSceeLyVr24hMdClvfAi9FQLSWLz1d9miQyMg4qnvucktAMy1B2o76+V3A7+d0NBm4ht24OT2uQgV3a5"
    "sKgtBJVlgE8DeKrI+mE7THNlE8OLTku8dwylgoi5k7mKrLaH9LDaujtwve7Da+tW+/CkluOkVcWJMvvxYxmkLWpXUR8vhvGj/AUk"
    "wJx5zY/awo3tgMmqxz5VJhp2ZUBFCnvwC6z2IOlOY0pd4A1iXXulvubYuHqo5M6mvtW5xrY6q5pYFK4x3os5obNAKLswUxQGVbu2"
    "52sG5lPMqhF/A6mu5RnCY8qVnWiemhtMWIVYifIMijMpRD0C5L0Rk+ihcqoV1EoFZBWF8BdmBlwWDzeDtUeYwUnRcMXLepqlW4el"
    "f4OESIN/7OJWEgVpTwLPuCMlUYYbdyvS3pDSoBn7oTOUXomiETRBxillkQS1dJj53pSNzzdCA8jKFuz55zWwuLmDqenBYZ83Ierz"
    "0FCcTCEBO5Dp2Cwqg0+OJtS18Rxgn31O7QIUz8Xt008koLtR1N8JmdZy3Mtk6pA0w51UTskogvzyhRoML20tYVg0QDFfmLBSH0aG"
    "MLYhWIJMCDfci2hPhWnBmFToCAQaErN8hupi1DNuvl5CMNuVrmv2wX6PQszEvYXvqdPi+aXDwvc/P8CdHf06nUJJLXAoIkRAWLDq"
    "G3GpLeAnJBjTyojifIMtBj8KGU7jKJPjFPIQfV+DbxO+QfysYSoaprWNwWLl+HavWLg+LlzBRx8XsOAkz0UeLlxEtEi4mErlc9YD"
    "IPQsFKnylyJpnuB8c0Fz1tgybRrKQeUE0gnIKJbz92VJQDVdRcmvWRQL7PZr0ipPmtzKSmkxUOFWFkuLp8I948JKK7bEz8wGqezu"
    "Kyvly7TmmpgvQVc+xSHuPgtqnYUQ+wxiysPeKRBi1hHZlzWM3lJxasne5uFzN/k4OlgESvBgwmQLXXNpQMEjLlSfx1USo1CSuo+r"
    "LC0T7UYH9NR3rp8DZy/T6ub0IwxlHIOZlMQ/0rAcTK2DxxzDQsGcGUoghoTdwzxPPQJ5ODrTh+gk1UGOGXlp05C+I8F6WVIPt0nX"
    "mY6q0kFM0tSfFAVZvUjh2FyYVWT0hSKYnXZFD9Y6ECaE2lfHV0R6IPQYPT7TKblQjurJ/7Klmf0qKIYQrYB9qXrhAYBXBDCEmjxb"
    "EPck+HBV3AqoJApDP8NoiCO4uoD+cC2CFKPYyVAKDUP4vASoehwHkGAf+oyIa2FttyRXMQiJOif66rNbMKaxMdhsrGCxudLYaA42"
    "2c2Xt24df/ZR8/jzm7PPbkvYCw4oiy7i1WDZVFZAB7DRqjZW8bMLW7q4zGU32H3jRg5Q5KBl+VoMdgJKkqv+iEZjcIhitfSXs0p8"
    "KtqAdhBxDlw9R1xAAl4oazANa7XZjZTSoGr5ceiPIO3JK7qE/h347uwMa4X+iwmsniyAyiWphKBFDg99mSnc3YJLIVtsLeXyTkgF"
    "DorA62cyvvNy4rIDrzO4KoCW+ptYE2haTSs8DrXt4+mbniE5ns7KjYrLgY5N2wTBCeop+iBo5enkfCsrdESRA9L1HSr7uDtSK0Mk"
    "fgQ/pmXkYSPn0npPr2fRSEp5wscp0EciQdZF9oupIpSB5VlBfo2jjAMq4MGjuPbic8tdW6THhfB2UXi7c8KLBdj2Lkgv5tKDxTSt"
    "aiQG2Zl6Z154sY45N9734BMJQe0yQZ2UDUOEI/RsGlMIFA00+wae9+G2kG2uFJ7OUGFKBZjrIE1sTLlXlarwU4n2FM+yBJUGo1IM"
    "WSDTygx426mt4SgNRxUID4VViPSeP8jsGKrm2RCuMCXmwk8Gk4TiFZFG7QZAVfUJu2hmL75b1s+hxux+waW580252Pf5Bleiyg1i"
    "Vg8BXtIDDHjxTILcnl0hydgBGQSSKAiqZU9KaYilSQD1xFVenZT33UbMSbHLFDzpw/LiPMoGDUlEMrlhNFZcNISno3GSygqUm0xl"
    "NAv8ba+xUgI8C7qT0ToIX6FiTs74RTBzGe+OV7JlfM3DRy0FPLWGyu9bNpRa3GCI+Px4Jqng/ZDSC08KQxL8NfCyJgs1ExaORLBh"
    "r+xSKbRg6Gms5PKagJojFIwTseNQ0XfBS8iNRrkfUoR2WJFcgzyaOUO50SSx32SrlgLtuG4lfYlyIAhL9N0Ula9/OA/jlsnaqTfe"
    "+O1dRE/3+SZ+mNkuhEVo7T/OaJdMF4yG1scYXdzGPYHByXv6xSoUCuGC3Tr8Gl7hfJj+svRUyruLte0qJ7eyYXnLOD7R2ZYRfOFW"
    "CtrRCf9TIOWaJ33729xU8CHvw8Ql22TNVezVbjZPrYHPWDIyN5EiLLI2R843Mr2yUqiWQ7Iqi8pBZdeNK1R+0cqPQbNAxk3UnOb/"
    "SbeQZC4E4M3Pxi4Vb1G4w14LHTyh1OA6D0Y0G0Zur3Hp+StX4R3vuEMG2TtoCFXQrkI4Ae9BYow/LCdhRDcO84M7/Nstd9qT/ubK"
    "889B0pRAFuN7U/mAbTO5zFS///0G4BZW2suVa/oy/ukf7wPaeyUHbPewV+HhUDms3a9ZJGrd80MSBNNaIlfJ79C+VanL7j1wbND5"
    "DCbMUGCLXtPgt435DZ7Kpeim+IuBJv9bx/8BmB5s8fw4AAA="
)
INDEX = gzip.decompress(base64.b64decode("".join(_PAYLOAD.split()))).decode("utf-8")

visits = []
total_visits = 0


class Handler(BaseHTTPRequestHandler):
    def _send(self, code, ctype, body, cache=False):
        if isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "public, max-age=86400" if cache else "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/health":
            return self._send(200, "text/plain", b"ok")
        if path == "/api/visits":
            now = time.localtime()
            day0 = time.mktime((now.tm_year, now.tm_mon, now.tm_mday, 0, 0, 0, 0, 0, -1)) * 1000
            countries = {v["country"] for v in visits if v["country"]}
            today = sum(1 for v in visits if v["t"] >= day0)
            payload = {"total": total_visits, "today": today,
                       "countries": len(countries), "recent": visits[:50]}
            return self._send(200, "application/json", json.dumps(payload))
        if path in ("/", "/index.html"):
            return self._send(200, "text/html; charset=utf-8", INDEX)
        return self._send(404, "text/plain", b"not found")

    def do_POST(self):
        global total_visits
        if self.path.split("?")[0] == "/api/visit":
            try:
                length = min(int(self.headers.get("Content-Length") or 0), 4096)
                v = json.loads(self.rfile.read(length) or b"{}")
                lat, lon = float(v["lat"]), float(v["lon"])
                visits.insert(0, {
                    "city": str(v.get("city") or "未知城市")[:40],
                    "country": str(v.get("country") or "")[:40],
                    "lat": lat, "lon": lon, "t": int(time.time() * 1000),
                })
                del visits[300:]
                total_visits += 1
            except Exception:
                pass
            return self._send(200, "application/json", b'{"ok":true}')
        return self._send(404, "text/plain", b"not found")

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print(f"serving on port {PORT}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
