"""New year greetings as small bitmaps, so the Pi needs no fonts for other scripts.

Each is (width, height, zlib-compressed 1-bit pixels in base64).
"""

import base64
import zlib

from PIL import Image

BITMAPS = {
    "en": (462, 52,
        "eNrN1jtu3DAQBmASKlSyTceLBGCZY1GBC5c+wh4lNLbwMSIjhUszVWiY0eQfkpKGch7G5oEsoPWaO58kcoajpaBoVi9fltSY5cBI"
        "qo+kH8rpKCeN4Avk8HoZegkGfJmceaqvkXMv1W/IaJbXyXiQ/nKZbH4pCzZ403mTCVKLmblkE+In1aZbpKUFFeOSomvSSOTCMkMa"
        "mk1GtIsY4YCRoiIcbn7bJOedEHOi91I6SlJGHobEF/d5lWH8igvTBwo1kbgN/PGUTdZVmsXjWhyEw33aJJJFhEGaKZhNIqjKucgZ"
        "pypByj1uMrKccERf5TONMFTeA0sEzKoFTY4y8WV6OZvU5IAVG5eBAq6Gkqeg6XyQCjmgKwxGD8mrb5/oOg+LpmshsVuQDISGVb5B"
        "skZEYXVccrvkmV4VGbjkaRoW5UPQu0Qg5x1ysslFyzlIdLfJuUlVJBeB49U7SrvKh4wJY2IjrzcXTWkwfOOQcZVGSldO5aXkLV0K"
        "rUjPi13lUKrUI8Jk3G+R7ks2+PIWMhbpM2cG0ZZ26YU0R2keq3RNcnpYciXgs5S8CLhravLmIVLdLFVaIU0ncycD5OcibZNeSCvl"
        "2KShbJt8WqUphS2k6+TCsxLydNfJeyk9mV0OTY7EWUEyTuenZb3bzFWY/C5jL5WU/uP5uZeTkHOVqASTsNAlbFgliqGXSsggakgL"
        "mYu8orxKnKLU7iqpl0sJ0006tCYpx5eSd9nkNqnQw/BpkhJ3qt5JyZuZO8CEyUclJPYVpBZy0mfe3fvaeuxsA3nL/TTXMI9zzQ4S"
        "HaNJTdGeMW+RT+4mrffxntgk+oDtJGGl6VfSld7XSXWUrkpuwvjfp1WWJmkxHFfpefN0Ff/Iskbybiphlns8agNruUnHhUxeyBuW"
        "qbRvxY+CJu1RGpZ5l2OpeF7W07JLwz1gUZ3k0nS14usLY3gKTngKxia3HweHJzJOMoZ+qDyha6f63jP8J68/IelyGf651N2vu/9d"
        "DqT+svwGMvt6hQ=="),
    "mi": (598, 54,
        "eNrN101u3SAQAGAjpLKpxBG4STkarrJ4yxwhR4mjLLLMEUrVRbdkVUulTOcHbD/H7nttHKlsMnXgC9jDQLuuNYCxm5su3RXNpc3H"
        "S8oWpkL6GwrH+3gQla+iNKyD96XKO1DL9m8UvDP1Kq+uo/r/khqQ8j0+zvxAYXYwpWs3O1aBdQr8OFMOR0Jfqeijgu9FI0r/PkEH"
        "g8m6uJpxgebhcPaOOmBwwljLK3YJYmcgdSGazBQyRNE04BZuIBLlJU0UVKEP1EGo2KgXfOYwzYVKPhqhaN5wj10TUfXb4vMoFHcQ"
        "KjXqB+1hzM2JskJlXjA8MwX1gxiok/nMHYQaG0XPAv5Rpr6MPjqhilDYc0HZNpkb7iBUXlLU8xI11N5tXXaLKmqinrOPPuNOQbBR"
        "eUH57Oq6aDwHgy8LSsMDDDM1mqLxrRAVIXumHiqVaDI41I4KOPhAW7RShUOITD0VH0MypSYy/oFkmeoaZVYUfoqJGjkMlYJzqvdC"
        "lUphJ/mdSwrTekXhQFMa9UgUd1c7lIY1pVeUT0w9wH2lwooKK4q+VJ36TOktChNokxpeUe6cyo0acGOEgRZ8NQUXKMq06yi9SwWh"
        "9A4FjfKNMueUfUWZS7OaKLs7Ky+Uha8XFphqQXbweIEq6loq6x3K8Q7CJasLeTVRo97Oq4kaL1Fjo9IeZYVyu1Tbg43yOF5JXaxU"
        "iLjpkTJAwS41V4bcqSUVKsWVgQYJNWLhyXqHknrV4w/DAVUWhRtupkjwmTIwYsrgF7TbFFdRHHrCFOTgLjveGxNFRRJLL1NUV+1O"
        "ikptV1zSgYO7WtArxbVdKPVnyjbqZkl1M8UnjmsUbYW9jWPqqU3noJwjtyuKSopQ+NIM/MCX/muTktO549NZqBP8pPH3jaLT2aLA"
        "lIInpF42Kbkz4FB6Hxyc4BuOLy2v+M5gUMB+mCDhhIfs9naWOo39e8s3AYcrfcTxeaLoJqPxmKwXJdyTbueab8d6dVM8PQw+0YDF"
        "JY3uV/PNzubumPaxXfne3uwQxqOo8//AvZFKx1HxOGo4juoPo0p3VAtHvKrfTG43CQ=="),
    "fj": (702, 54,
        "eNrt109u3TYQBnAKAqJNAW6bFa/QE4RX6UECUMVbeNkjlUYWXuYIUdEDhEEWYWBV0++boUTZDoz+e0gL5CV5SSjOTyTFGdHOPfMJ"
        "5ZmLg7R/+Or+4ufPu5M8uirFjZKv4Fa0PXFj+c+6q/PfXLibC/+C++RzNVdcvJ47NDqVwx1lNjda2IC/ZDluXOGO/MqPXISZOyfJ"
        "kY+veo+7TJtLtyI1YWeHMskk7DmI54JtvPcyyA0atckCR7ngSqi4NiGB8b3uruBygpu7C6j4De5CNwhc3qK5+I6cKwMnGeH6FdeC"
        "rM3Nou7sq8BduguoBLqFbpIZbuYaDZxE0SYL9N2NGM4DN/t7uuXkznBXEJUuegQdeiwj3apNGlj9truZwzF3scsLUPyuJzeHEjFH"
        "zOxwCzeJuiubFg2sYaU7rY6DxMLSfffr9oybSneX5tZxe+TGqu7m5KeTu0p+NUihO6d1d1+PgAq65LjtLqsf3Glj44CZLhpYsTTN"
        "vcitZHM/wv0BOxfudy6om7F/f3R0ZXnhvLpAvte9jMe/sXHAwIoG1qTuiKaLIEzdt3T5NDzzxx8uN1T4wEuTupidblF2WdmIfGM3"
        "BFZZ1BWkCp+auVKbuz51P3LDmut2d3rifpa8u4w2985cpADTcTq5ka7j/A5XS+LKb05a8zzQna3PSDeW5ha4k6g7SHc91vfTZiWP"
        "blwwIrobe4q6VQPvpd37snX3jbpibuzuoBsLMw7dZc0AgZ5hdxmIDoe7dndBUTAX1uH63ZXDHcVcTF+aO51cJzeP3WDudHKjuojo"
        "rjdXmHHN1UCR5t6t3b2lG831Jzc1d+puaKWC5bO58ZHrT24WVouiq9bdlri81+7G5v7CkZubzNX94NJ5vFl/bbrPotzsLnaGDhDF"
        "8c3uJtG9CJeN6mqg2P516W09uzP+LObWqbsZ7j3cdTzc0tzMRnMZ+Htz4/uzm+hmc8vJnaPmcajdXcy1Rs0LC7Q8hlv6/s2JVXM2"
        "dzm5fFCF4+luVjcRGy2PLdDqDpbx7GIAt81lAytH5juhubG7srtzbO6HB26wt83CaX/Jle6m8pybmmt1He6i9Yw1TN1MSdfXw73g"
        "f1ULI9zKMn6sL+sZpjuzcWCptcC4nlxMEQ3NXcT2A3rom2x9yYTh+y2soe+HZK5jI4v4YoG2Z1ipRuYD9vnuWl6wwVz5rHmB93Ho"
        "eZE0L5ydJDZ9lVqgvY95MGXj/EV3+Ecu05TnjOae8li7exR7df32JI8d1sU3d7ZAO+/oDxR6nDncKO+s7nzCGUAS3cR01fPZfa87"
        "7+l6FqN7dZ0F2vkMrbPjeYfM7gZz73BmWRPqcU1bbO5v3f1Z3dWxceBELPDksmRPYMz1VndG1B1sioTlxzOmO+KkcdSdyeoO3EHr"
        "Dt76FjhoHz3aTvoD4c3azsjt3PuaYYu+M8f9rPuqn23toMsXtzZO+Qh8eP7d3N/5hOqu8rmWG6/llv+Xm5Zvru78/BXdPwBOclmg"),
    "tpi": (337, 53,
        "eNrt1cFOxCAQAFAIJhz5AZN+Cp9GPflZsvGwRz/B+gd4w4iMA1PawbabevJik812hpddwkynQrBLwTjf2cjSGuoXeAFTRyEKOzVq"
        "spBwPaSJU8Dk4ymqb9PMKGY06JPUm3xMgVF5RClTaAskTENqCzt0XKn4DQ1LNYiaEg5+pp5RF2ygUszUAWoXJFQ62WkIQ6yRxbTK"
        "EpNE8c6bD4j7dKo0ElW4bD4hzTQwOiQgmohqXDYAeZ/6SjNRZBE/QPQ1MoppooC/AeXo7BHFPxw7Gkwy2BVEX1JPBVLc31ipnXQy"
        "ScHDliqio+IUl4hec0cz0tIMRJ3XmVFgVN6kzz1NlYpG8diwDeBS6QWeVlqeykLtCeoqLWdWS9BTX49voaFQe4baSqFR6KnbUHme"
        "qoU67H9G7YZqCOep+EGpBH7Y0rzQqVB5g6YDaqgtGTULxfDOxNaEXhNVuzSKexNba880G75XOdMBJLb20KiqtDwj6wnohUJan9hd"
        "2kpgelrGX9D7VBNNh3QtrCI6D6K6paDgi7dLnqkgGjiV8M5pbNTiIPooY46oQyrgjfWrC+3tp+vQ7CaysCMLTBdEcfb6p39FvwEV"
        "o08T"),
    "ja": (534, 50,
        "eNqVl02uHDUQx6vTEmYRYdixiDBHyDILFHMUjsAB0NiISOzyLoDETZARC5Y5Qvopi2y9SyOsLurL3e7MPJQ3i5mWu/xzufyvKg/A"
        "+fMNPO7zrXwjNv6ZKn/75XGIn3j+wognhGgH4rvRai728PUw6GypVDqCzEZELCNitYdwYzBtHeFqR5T/QZTrQZmviPUBxDoizHla"
        "7yNEgysv9vVwR9BWbXTCgZuwtPkmIncDtq7wVOYYAnlwMoQfEWCI7UAkNESQOTqaTojpQCyCcIh4ICKKZAgRlx3BgwOCwnZGzCOC"
        "jdWLGivPiVl8UEQzxJRHxLMbCHqYP9TUBAGGKAOC5h0IVtjHCHZ3xho3Pt6O4EFCfHkgRBdLQENwqkRFrBQDoBerQ7KcePWILYo8"
        "Gjw/I/yOUGkxIiCkrIiJNtQiLx+xpKwICSh50xElaML6AVFANkXqA/ZC9kiB3eCFrN301HqO3EI81ZjRC4CXGgUACnnjDIfNbxIn"
        "LCOinBGm4sDReaYIfkkyuTAidhctRxgxplne84kkXNkjSK3hopWCj+ZCaU7apPDviF3gA0KLx1xV7fdNUtUXF0Rj7UEE/0TLoTIg"
        "8OdVvArF3wlikUx2q0mrI6rHAREGxITTqrHJ7u/CCOEu847IitDE2hFZEY4zBecquRXz/I69EKcTHRAhVpocbiL0Z658mo4R+o5r"
        "/SQqpjo9fRLiA2ebw18XMUmS6LPK+IUi2hmxXiFEEP7tjoDKTvVkbybwA7HCLcQC4c1dERPS1Q90WG1A3I+IrgsrnYZogWrf3RvN"
        "mYtGun4aQq0dFhJE9G/zgIjLjkBUxCtDuGsvwsbJEh2OiJSvEK8fRqTVEDAiYETIob62anggcrdDqb0v5xNiOyEqq/P3jlgMMWVz"
        "Zu6IDfqJgLksrwnx7oTwHTFnS1iviMu0qUmyerf35zYr4g9tLhE7gnckiPSvIqhaDYh1v2jsCIk653+XFp+uNHh2k95d3AZSLoV7"
        "Rrxn3ZLY5lWFaAieLiUm/aUIj3yFMO6B8FW60I5wVh8JkRaTYPql8txItdqvXVRHLBjhGeG0ubs1aisC6TtSpNN9fR4IQS1AkPJ1"
        "INhTz9lDy/jK5+E02TNrkS8P9PxP5SIe8TduIsal4wEH/UIUOkJwToIRqaBLdpDlV0gIylT8HOS4pKID/qlR4ysfR1gQ6pF/r50T"
        "rdGwkSI2KzPC5cKiCPY2MYKvIbz5JdyzXbDDFetIiCyLsDmBNuvwcroM4nbJCB6hbRRrxdVulRw/3v60KLBzDeE2CUxixKSbxxIk"
        "jloawybH5qwZNTi4hgh8N2oQSbpFiiFtPnsJmW6U11BBSfAr7FxniMRqEgSoeEng+YkYtKNuzfV8+3V2K9BGotfYsNo915wEFdZe"
        "EXqN++LGPwHRarVS+qPK9ZH/R7gNwven6/ljP58B/Afk0K/y"),
    "zh": (222, 55,
        "eNql1Dtu3DAQBuBhaEBIY7l0EZg5RpqEV8kVXAaIQQU+iI5iLlS43COsurQ0UoQGuBr/Q2qzlKXERVRIoj6S4mM4pDuSq6GNy3rc"
        "vlIbpaASNWGG78V0WBtPxVwgszTHYmYkw7BQmWYWQ4Un5kh2ZXw2KYUtS/J8bd2pnftru454NoOHF0tUzJNaWMNlkv4aHf2xY7GU"
        "SfsbMT0b95W1o93hrZnyAn3mQ7ZILBaytSnb3cKa4H7AzMm4tujkfzbOFppgfFtMRxbDTqwNXTxjojwWO8a1uaWF2mwZxLeU1maK"
        "PafwD/NruzwZiZWaCJQR65wuts1jYzy9abunbcvzu03ycR5ZkH0/m/o/k7l1JZbWdp3nvm0fUP4o9mttFuVAN2bUtUl0oDfPKpLp"
        "h1c2FUMcmsP+PhqfjwMnmM07UKznYWWKO9aI2P6wNPfQwYg1/tLvfy6MHzxOADHa2v5xYYqRAHACoN6Zx9+1aUZWwAnAyYQNHCpr"
        "JgRnsXEywx42JyiV2tROkmwwkjCZnanNpEY+w0ycEAFjZS5qDALxBUMA2drk7AYekCVaBDtqne3IaBKzNeE9ls7XhmWP9l4MtRaW"
        "EAs2GI1MpzssjevqsUhmvFQwJUtua/siqeNC5XiS3aTKPknKQYs5+7a1XeFNNqlkeHpXJfXF9QIpCwft"),
    "th": (265, 52,
        "eNqF1DGO2zAQBVAKDMAmCC9gmNfYwjCvskfYdCock4stUuYIuYoAF+qSK3Dhwl1Cw8UygMLJH1JRBNuIVMgW/UCRM58W4t7lvPj/"
        "JSkuCE3DgjCUF4QlWhLPS2K/uBnn7ZLoFkVYEm10VyNNeDd+U3joY/t0XQ+VrsTH4Ua8r3NlJdwzxHkSauzDZjX2o5d07qM9pivx"
        "YbUb+/Gm6HcfzeFW1Fm3DWnv+qhfroW2dWQnrBG6j0LeCArlk8ha+n5PKOpGQWj8fTGFCwm8EfzEC22GqWJ3hPgryuBcYByTNoRO"
        "EqokM++nCBmEFTLUSAaD8BvCzWLFVIVKSAluxmP5nUP4HST2wvMVoQdBAbe/IhchiQbZV7HeNJe43kyCilBEWX7uilhtmte4KqKh"
        "4DC18xRVljSJLYstRJQUWoS7bSjqJEj2Vay3zSWsWXTqZ3wUtnuUb0kH5Ieq0JlXmiGE+YJzbjq0NBnUwI9CZd5tEbx9FhjF3XpX"
        "BYpnO3lXmCoE5giChcwsdNcQizATWHoRmg5FKHpNiOdMyLcqDB2L0HROph9mQp2qsHQpwtCvpPvVTOhDFa6jImxwSX9bz4R5GYWw"
        "VXiT9I+5sLKKvTBVCJ30aS72Miryxmehi3A4vPo0X2mSUVNCbzkOKJ/rUOnjJJCfKKOlbGobBDISIM5TPQh9Y0FfPXJTRYS4/BOe"
        "xT478ilioDl1u5ZFZIEQyBMml7HNBuKJxaHbPUBQ6QtCIA9YIAvspn2SRWweGgguC4eehZDx04DXtVGWt2xaFr6ITshjEXbgBAcW"
        "+CmyEKPAQGaB4HoEiffiTYAYquAzKlgYHDxUlcWWM8QnkUUu/0YsFAf3D6NVLRo="),
    "bn": (264, 64,
        "eNql1TFuHCEUBmAQBSWtOy5iiavkGC6iZSwXKX2EPYqRtkjpIxjJxZbGcjORCS//z8x6Elu7FBlZK433W3j8vGGUunxdDb5X1yOw"
        "GwEZfK/bAJg6AHYeAFcGwI9AyAMQ0yiGaRDDKCczysmOcnKjnPwIhP/OySMnp671FIXXZOXLxTBFp0tAXsXkC0Dj465cAAYfP0fg"
        "OF+qYZbjS/20MsN8qhXlkrr6JkdpZ0ACuNHydhZkgGrkl8gnwFa1+KYQWPn9BQhAqPgjcNIkTMnmDRgCqco1gB2Bv81+Nh/AA1gA"
        "IwReZOfvsq+GDRwngADgALTcJxU7OORQbWIXFwABCABKHqEBrv2hxOZQhZXZJyNvBSVwhBeAPYDrgGuT6pOVQ8FQFXeCggCu+ghc"
        "PCr2yYspSLGiWIInEbe/nWNjg+JfPoVqihOFHAjc43sLQhDnDvYpFIAKgF4COL7WSCCygKcUEkAhyAD2Od1EjHcCDwATQCaY8PRb"
        "zEyA+SrBXrYRmgrIHb+LTTXPhQPcy1819I1ZABKfO/gh2yp6w+jaQUR3VOZAIATIofcDJiIIWqYOjCDJOyQJL+wHHsZBVMBWAtim"
        "JWlErWJhUARxUu7hBEwFUPG54GTgXmC7uRIVeqMtzc/439Ewbd1N5TMBy51PwKIfNGOJkpbTGCCfQNx6EqsmqAQIdAOaIPZFJRbe"
        "wdwjWw/fte0xFJ8inLaRLw67HFgsOrI1Klu092lGFnj1uA2wdzg1K+ZkPHClL+efR+902GOjGXdaT36/rqy/rTgcSuWKwJaTn+my"
        "HO5i1zxjlmZTH2B5/NcbTI8y2fBngefgfFiXNwBXRvB9vVln6+mdAeu5PW1AlfW9b5L6A1cZmAE="),
    "hi": (439, 73,
        "eNrt1z1u5CAUAGCQC0pSbrESV8gBVsuVcoBoIJoi5R4hR4mjLXKM5Qbr0gXi7fsxeGbsySgUqdaawrb4xhjeewalPn34UfUcfu5j"
        "pY9BJ4tfyJTrG0qbupjpY8PUxfT8lUzlPvbYxw597KeCdhTl1gvIKsDOsbQp/9mGUdphApnESYQ0Bk5FSqvIUeTxLv3wesmbkdue"
        "sMOnmK0sXGPhQ+Y/x9I5SwNUpidmvrEBoDJzzkx2jbkiLKpHd6Qmbo9FYg58YwFeibk4wMsL93llrZOOmYfQGM0VMwvwSuMZPmBQ"
        "mW6M5/mc1Xm7ExZWNlxhfN8v7EHeLbhcJ8DAL2LJReoCVfEDl2WDFxoWNgsrdl7ZG7Ih+RjeIPvG8E1hgMhMZ4mSbKbKLIzI8Jo6"
        "MdFfnzIljPtxzv4mfLqZAzb3yRLDWV9YEaZ22DtFCQ4ARTmzgDklTOcLNqzst7BCOTUS85SYoynK46wKC6eMuowMR6dobJppyplB"
        "XFjGCd+wgdlbZpYbc8zwvTzdYuZPmWE2ElMw05BUhtOtCyeUZ+aSTAAnysIKjqQKiZm08RRcGZuECKdM8ks6mQKziIkamOEzqe0j"
        "MRBmN8wkT8HliUGkKPEyfN/wxFc2MTsw00DBNQkblX/D114ZZ8DCzMwsrGygRC/ce4An4OLWmF3YkIVFrh2w5ht1A+B4wQy8nzIv"
        "LKzZbSb66+fCzFaGwcqnWqoynnouLFxLmM00H8+ZS6lvrD4YhCUpcLQk8MywGxr+HGdmrSg0FjhN8U18XUlYoGjAbmDGHBO33jIM"
        "AK6TK9Mz10muLU9SE2XaTxmGJjKO07ZukWIeiUVh6pLZiRjO2CWjZbUUczf+2LLM3wBIGzY1lu43zBRmYcPsXJmd1IZpeZofhQ2N"
        "mfY0m7dMzczcwlypbEiVmbLDHpiZZUj4w8NMj+v3LW4Xy/fyTst3M6xr8NZQw60l7+hhZw0ebixCddplt7Y4w/Td7jB7i813e0v3"
        "4RbDPNvbX9xYzmtQe51cRvv6AWPXxpA+0107rq4tl4WufaGBrl2ohr7NjLsatf8AmLz7NQ=="),
    "ur": (365, 54,
        "eNq11jtu5SAUAFAQBSU7CFvIAkbDzoKjFClnS0gpppwlDDsYSqIgbu6HZ5OR4pgiFDbGx8Dl955SlO7VQtIFL658KItb3OanI2+X"
        "dFjRGla0XdJhRWtY0RYgX9KWLg5AXdce6oIOkFZ0V+p6lLEu6fSNuqzoMPfb1C+0b5N2cKbxNoBoD1hu2qzpLuNdI62T7dCB1gx1"
        "5zNt5rmMtB7PtIJyaPhSx9uqCgl1nbRuqg+t+9ABgwqJNe6MdqJpPFyftGvU5Im2ePFZdDdnmnpiJt2w9FxrHHCf7f86sAbWYeht"
        "TGhBEpOZdVKm66GT6cpVXq7hpjO+7jImsGsQDWh4uYrGVm+6Ue9CxvgNPLLOOBS+RJCe2GKxnmrhmTRsuNTwLHXwDC/A56qDFEoA"
        "SqgRSmKNSYVRwJozkzbjXbtpP2nJF/+Z7rvuu85ufG2LPrRm4yYt+WyHdruuotuu266TGV/jvB9a8c1OWvJJj2dfcNu8cSi8g/BG"
        "Ff2Ff/y5oSyGF6W6QPoV4A+f5ThSifUv+M0Fht6A9AirixnjzhGeeJPKkY5v7CjAvOEuUX8wLprmzXclB+5ooeLjgxxRbWxfOUby"
        "9Z9uA9LeZb0tabWiObgfJ+Tu56Tbkq5LOi/pbSXKtvLHylycyXc7yny3"),
    "ar": (479, 51,
        "eNrl1kFu2zAQBVATWmjJI/AovFZ3VE+QI/QoVdFFlz1CGfQCLLohEJbT/4e0TFkx6qabBDWgwFL4JM5whvLp9Def6ctyeunnddjp"
        "8/r8sJT+fKc3aP+Hj1wXh9wY6DWPcx6uHO2NSvNRbbmsimDou+2s3rC8drB2Zw3nG9SaOtqA+Tq108W6nVXXrJOxTOg2a8s53L1d"
        "24G/MpaSS+3QsKzENljG8AyB5tOIlHHOOLGpx2L7v2RnJ8ndIoc9YCU8wRcskFppDyp+s6bOvKPmcxaRizU8sVmt0K6GF9fR2qfS"
        "c7K3UxWtChaG2jTroozWPdZubZ16MLRzRvJHW5xmbbR+Fc2ni5ggrF/cSmsTkoCqULvASuiWZTCnKcMuAM0mrvNmI5KwWYYvBxsW"
        "AEs7w5426yICmZpl6djnLBeo2cx+2iz/DtZ0KwebYafKq3tbm+Xyh8oSmPfWrRzgohE2DGxsFjGYZrV0WAeM+myLwSo2i8zIgz7D"
        "q/Xd2m4naQUjK7vW5pl2cboWPrVeoGULeOaOFZVa2WmTNSvNTshzW8eQ0GAYIzEkr3m2al23QXovxJkFUWyda4i4oROGw1ujrSQH"
        "PifjDjPqFxbt0hsJPZgthvnqxBacfZLrj85RUuD3ZNu13Hr/42XU/Vab3+F5O/v+YFe1UW3sVntgSoPN/oa11/ayU24W9zEHu2g3"
        "r2rXNrocbbrXnrfBebBWqtpfOL7heOK3/gZQu9hzGOc3A4cFJBwrnY3UIAUXHnD8kKzzw0Ws5gfhnvHzEi5L6ys2RS8OlS2Ju58k"
        "L9hzkBosTe57bBCWhJVHhmv6rEUmbkDVCpvTcOYIK7Ns2Hxrfy+Ewg6wnHzcrC/gES2Y73/xmn/4/WFe3W8X8z2++Mfnm7K/ARvv"
        "Qjw="),
    "sw": (576, 54,
        "eNrV18FuHCkQBmBarMKR6x5W4k2WR6OtHHL0I+yjpEd+kGD54GOIcgiWMbV/FdDT7ZmRxlESJSOPNWLg626oKhilrn6ZcmVHV77f"
        "oUVRPOtMaDc0n3VClq+vdJKyl5yi9K93snKXnIpH/mOc/WuiovwlhzB1v9yp6H/Jmd05x+Yd4fOJw0HJjq1bx89jYpvD95ktayFO"
        "9IF4+ESkiN6T8tEWB9SUiQ4ktxFo8RRdouiTojuiRRwMWWwOGyeeODSboumGKB+dr5S6k8TRGGgzsePTRAbt4tyIE5qzmGK4pYgT"
        "8ee+UXZZoQ9lcXigfe6OZifvnQwnsoPGenSAujyxU8SxGIg3O645RZwDUyokcZIptqKRxEnNqbY5Fe1oKH51sq7D+Xj3Amem5Lrj"
        "ynA+JwrNQZNenWTL6phqFl+b87Q6irLhh0hSAuBUONXC0aRZZMfj2btj4byTKIHz+ASFnfQ3YsrgrqdZN+eJnWyIF1Ej2TaORKMt"
        "HG5GnP+6k12SGy1BlpGdR3F4LqtGX92csBjcoDhm69AXKAfKvjstrMSh0hx94uTu8H8tzu3qRHlgXlxkCDsPR8e0tRVHFrA5/EFR"
        "d+5pDgcqcDTm+YUJ353MDq85O+HE0fzBNeeDOHfP7AQ4vORGci/cD+eGHayRxOHOwaTScA5wHp6KXzABzfHDScPBqHDGIX7qjePh"
        "hMU2Z8YlXju3WWaHHTo6ExzTnffdqWFx3Zm6E4czw9FnnY+cbt1BNPvHL3B8c/j5uhOH8ymZ4YSF17VVRTiO7sS5aQ5SYA6YBsM5"
        "j0ojThhO+IRUuT/nLK7o7qCf+5YqeidOGHZUd5bViVIGThxaOOclcMXBHaB3tJIXCPTm+O5wKeKcb048OiiZWLHmVHEwfQorJnmK"
        "YOnO3OIZgRC5Bp1xZj8cflsOC0XdscPhd3cWNxzk4V/XOK68cswrJ6t/hoP84Vq2cZbANZrz3VVTp62DOuVwCdQgcRxN5ehgW3M7"
        "B9UxpJC5PqNwbZzs2ZlRFYdDq+Pg9DgUxzSH47CwQhuH67jlS/U4tD/IMVunKrt3Zs8HD3Y0bzE7B4NIrXmhN47lI9Lz0UFdxzHA"
        "0efc9ve6cxI6o0a8NEdtnYKvHk6d2+7knRO5lGvU3+Z47MtHZ+p5unEM52nhkE0b5ytGc4ggT/sRidazDxz17+mpahyQ7OZg5VJt"
        "W4s79+MgX/2Dg7c1ua76iY5/o3Ppxw3vnW9y8s91Qnybc+m6v5sjZ4o3OJeu+53O/+qdgJ8="),
    "el": (705, 57,
        "eNrt2Dty3DgQBmCwGDCkb4Cj4Cp7EFeBKgUKfQRdhSoFDn0EYWuDDY2QAczev7sBCBySs5Y0duRJBL4+gCDY3ZQx//Oj+cpBu5h3"
        "//w1ePwD/wRMRPE6PB3vTsZGM5Zr6RnQ9CbYncArw8Ovh+9vBtPvgf0N4emD8NliEfh184bwvIH7HTy/873ZwT8ZvOoLl0/o6oXa"
        "8hQAc3RzYQP3Kz+YWa7zYUiOaHWxX3Gq/5sM39lDwtGBd+PvSLh+wF5tAY6AsdlRYonhkafDQuR9l/CIXU8k5whsidAXzY6WDEtL"
        "YXQfsE8GWmAc4PMO4Tus0QK7DHsemMDSArzYiO0w6kOrMKFfewAPa8ewK7BXGOevGZaWwpACkLmB7wj9uhMYj8cXGH/HhfviO2b4"
        "SVrGf082Ag24MDTwPffrGeaba+CeeoaphVNHfYWfL2BfYJzIFzFMx7CMORQ4WIYHDGUS+Ku0jP93BZz6QNHHBv6CUw32VZiTAcMd"
        "PQisOwHP/ZB64hmaZQ3nlsKL+QvPd8kwr+ERJ99hTR7BieHJZRjjXHnqTYX1ufxDllcyr8gtzA9kGnawoW8ypdho4TEVOLcAPzKM"
        "IWxgiyd9j9YB/LIIbDM8Gx4vOB8KzC28no88FYDHtIE5TWl028JYoC0MBDOc9nCgl4j2W+AImM9QmILAS4WXBqakXTUwAsjzmoPX"
        "BnZb2FHosJIPYIxgaGGNbNfg0MIjb35ZjuHuLbBlabiEbYVtgeXWsGq3MMfYryfwfDEV5njE7o1TMW5hz/BjPIAtbR9eA9MxPLWw"
        "HH85gWUdX4XHDGNuB4Epw08ScF7CwToeKbrYrOMML+ew2cCaOE/gcAJPV0assUJgJ/BFrECyy3COFQXuNK7ySS4qjEFmmKNbLFMx"
        "OSTrXXTDC8lT8alGN4U1ugWthBwitsJjXhUcj3n4DA8KX8bjDMcmHk81HscMLzjGcEIHVuHAif0ecLRcKmgGEThnELw30a19bDKI"
        "wJJBKCrMKXuUrJ30zePdoaROwJPmPIZzS2Fc3OQ8hgfNeUlgm+FRU3fQLD23cFfhrsBGYbeFe83SklC5PIgMD9yBhACuDKZcRWA9"
        "4d61muC6LdcVDFsd1dzAXa0riKSgYbjnDiRoSS2T6x6GeS2nDOdKKBgvI6qVkMKmVkI41nOnI7+e6EAyCGZlLZWawlqxdbUl8KCj"
        "Mi2ca7eJ9Anqt6Dne+ach/MwMz9WP2sPXOWEDOdqM2D5d7XafIW52jSlCC8lNOPI0rk+HtLn8/r49etf6uPXX6/PYvflgqiecnNI"
        "7/9QPoIf1hvA+w9lrqZ+EVy/Jm4Lo566BUxmD9cneluY4+nH4W49+p9J+fS7LWxvAvf7S/ES+vBheFjMf7+IRjY="),
    "fr": (361, 47,
        "eNqt1cGN3SAQBmCID9xCOqCFrSC0lAqCn/aQ45a0SDmkjHUJHJFCmP1nwH44ayvPUp70LBl9hmEYj5V66BeiuvC7pmm+pK9gXftD"
        "VC7pR0KayqaXB3TedPq3NmnT+X9ru2y6XEh7DJe0u6q1HOx33g4C9BykJq4jyxfMZvCfKmtblEXOw0+aTfEZjhfzuNockqIfxHez"
        "cnhetEdewi+KpmAThkg0QWOcXiD5CAMORnTAROGNFvOHKhbiWoCe7W+M0ytFzUfIqUbcuAAFjGBawoocMnS0PM6lMUFqTjVrzWjT"
        "XiqHr5vGeJnkJoY0dZ1ZzyENmqSQbHXFkF0ffQbadPSoiq8aaNPZVIPZpb5NRXZD9lkeo9lBP6kAbQBSSC5N1SLgrjmgxWV+rGvE"
        "kqxMh6VGjVHW2K4pmm7ISu46s5598siKSzwTwuWMLx+0O9ala+wFi9x6xRveHC+OwJAgchwz/gjpQNOhjo6OtDnR5lC7E40NjPq5"
        "aT9qnBz5Vb8c6PCYvrUGSdUNkSycUHnTTvRyqsuBjg/qubX3UUPKAUsGW52MWp9p1GUdNPatvvylIT9hSs3xUavvTS/qm5JCveui"
        "PuPNMVyxtb07qw6FOyotQ74tzUAxiG7v5aaloxPtNE/ZXruid9p/1GadklpjqXftRO9OnruD7nppvWrVVrSnt7vWvbG0b5r0wVVP"
        "XQ8ZxHRVOqN8GqTHrlpJZ7NjVaHaM1Bv9Hr3YZb2r3dfugmTcEd/B7bHa0M="),
    "is": (454, 57,
        "eNqd1k1u1DAUB3BHQXiDZJZdIHwFDlDJV+IGDuqCJUfgKkYsuEYQB8CIjVFdP/7PH7EzbdqZGakzaeKfv579YiHO+kzUr1UQ53/m"
        "1K+1vwTGAa6njdvwBt9mfQLKAbYCtDZo0i3+exoO4zKutEapQb48gGoYl12KJ1oqnE/gRMsGV2G8sPmRrT0l8hVOx1APkOrDDgXF"
        "Q+g6TLV7Hc7kj6BZNjiVCZYD1BQOoeiwzWSHhuIujgMUHbbO06qvhGLe4I90PjRJTAx5Fb+fqUCuCPNY4ex3UJZwGPTuIwpqcuIG"
        "m8c6QItn9JcwfocadUSF6oHoHtPBgfeo/Nai8reAlu+hCYaIreP4VmjSCYzC/IzWl91BxOMsELHlvwaJUKH612ES5leDE9czxwIR"
        "Wy83iItPtOgBkjC/I60ZzlyPRkGGAEGNcDmBCwJXoSSVeKNkqKPZQ0dO/zmAPHPUoFdRJ7mDZoNoxHXIo+SJXBlilJFjkOM407dc"
        "nW9xxIRniC9f4DxCEzYoAHGvrxyYKCrUfqLPDVonU4eJy5xCv4d3A/R7yJ1tMK+uBtHaF04cGSI2I2Q0QE2nMOLJ01APEFOR4XoA"
        "1z1E7CrUF8HQod1BwzBUSI+gGiAVaDlhFvj1GfhAbSNPe8ivLt2gdZwHRig7nCmUze43qJ6DqcPlEcTkuA3uwiFpgGUBmFBgGOF6"
        "CucBpgrjCOkQxgZlhTplCDRhK5f+o8grHV6CHCDAJKRMNcuh++90VICuwolh4Akp24xzL3mG2NVWYndkqGmKvJSwOlyDyLzxxoQP"
        "gHcZ1rcV//BGFgVSVBlShYIhYZn4kkoA6/txLrD0X50D6xuZf3JurXk1ytx8hx6Dwlbw25JrZ4DSQBA1kyNV3acB2g2iVJ7VnEwB"
        "Dedn3C9pgQ8DvzjRbpBnA8mWYSywnnMUyiqUK6uCX0jfU76xQcwsHxIQlgJzsMrPdkTMr0CIfmbMi2nlKoR0L5z75HBgFOTOPS6+"
        "Fuo6KFcTx3Pu+ZBoB5cLYLgWDifNmcQFcL0WumvhUUxf+Bj/PPwP+m2IqQ=="),
    "pt": (409, 44,
        "eNq11kGO3CAQBVCQFyzJDTgKV8oN8CgX89yE3IClF8iV/wtwY/e0Mq0oLY00jXnYLqqKNqZ9YjZvf2KO+3fniki+mVjnCQuuy/qu"
        "Kd8xx/sm3cz+v4xcTX1tpqF/N8eT2Z7yQC5TXhmAh7FqLN7O72qEZlx3tRmLR445lCjYCzVW/NGDAbNyAG+1LWIiPI3DUhezWQmi"
        "/wzDKSnD8PU57DH8MIuaJOui4eFXWTmFxnIKTcDwZI4EgyF3LiErp8Ac+Larwdx8MVmN53WYlPEYOsUdWKeqSWU2rpscJpNoiqte"
        "DW+6xdJNponNxBoqTSyIQkmFJhwIqLTHVYPI09RYrGSuy4B3s8U9FF/D7uRqrEZRDaKEddWEnSbsYff403jLp5iwq1mYAc1gN1Lu"
        "psoHllUTy904bjwX6wbXYbwaX3lBH0ENAqSGz29CM/E07uim4hX+ZrbJmG7y3TC2huG5GOy9Gga0mY252I2Wd3xpsHHDLKdJxWgm"
        "NSPdYM1fw6Qno2UOc1zuY/t9luk+VrRUQ9EtRaXdjDkNkuxNg6J6NpoGNHLZH4zo/sCsbX9o1mY0DZgZr4w8G93S2bR8Q1Q034wa"
        "PuumvecHjW6pYZP5oBl5jdrXvGazbHm9adX8PI2djJ9M7MY1k6orZ21Pptcp+pLWKftdq9NNI6UmneZTG17vBzTsBzxk/OghcTaM"
        "VTOj76CstO/QnH0nfG1Gf6Nhf+OhefY3/2R+04w+ypJnH+XhfPbRZTaMb1Iz+jUN+7Ue6KNfm957b2acCy0smM8wxnEWhfrl7w2/"
        "z79THufPHw5XyEQ="),
    "kl": (544, 54,
        "eNrt1kFunDAUBmAjFix9BF+hJ6iPZqoucowcpYyyyDJHCKMeIFTdINX13//5AcHODB2prdRFUCINw/OHGZ7fszE8wmBuPOzcxctX"
        "xPDz1YEtev3g59pwcoaBf3/daNYRtxldejeuGdvx1jjMj//U0MtiSOp0yCls7HKDJu6NBkNtuOgm49E3aAA8QL4Gvzlj8FMjGu5g"
        "3CQGR4XBIxK0dvbAYviZBjA2sGrIWTT+K0bMatyjLwzQCHsj0OAM+O/UmGkk419wRlTjC4bS6O2Mwpjc1EJuGdSINMCnw/fV4CxL"
        "Y7A/CkOud5BwqJFkUC8BSKsxlcbIx94ZpzzPPzX4e7lk02KMDmbuMGQDakxhb3xsMJXGQzY4isYZfSvJMTAFPEPsYuR3txkfTFBj"
        "y49Hefdubhk+5jxtl2GTi+1i9G5vcAHSMDvjKdHwk4T3hTHaIyMWRsxGg0/Q9ZKHhUNDTvbG81wZgcNcNQ8b90aHymBq0xg3g78W"
        "H+fQwO8MJiuncWR0b425MCRLxDkw3GUjbEYrBg4NXxiNGLGYR5eT89AIb41UGJbJ2mIOBwaSq4yXyuC6YUM4NMbS6DXXX/PDRjHq"
        "HLP7HNOCtBij3DCvuZ3BWtSmwzzVwnjByOGNRDforhoyw9PeCCxfvdYgXbfXDf9qoDSizey41g/pHDJQIktjrUEtPmOQuqBGzkYs"
        "P7PWMUaPT8kiR+6NEzaDmcOeoQbjvJROretaT6VyPjGqrXNsq+tqYDOknaxGd6PR1Ibc3Gif0/4itePxUq5j7VH5ypbrPOukpWm/"
        "1T4nxgN+ypoLlbH0Sr2C583gzcfF0H7LQknjG41YG0vP5rsUY3m3Ji9xlpzBprXvc3/Apz2zT1Zr7j6thlyx65rjKGNf9yTb1sI4"
        "OSs34Libto3MyKCpGnXLcbQ7ejfejX9s/AJkSznW"),
    "es": (443, 45,
        "eNqd1kF22yAQBmB4LFjSG3CTcqWeoCgviyx7hF6FnKTqCcqSBU/TfwaQkO04dpyX9yyJD6GZYWSlbn7M6hb1yCesp0Nb/KMulOnQ"
        "1U8cEa0XLlSlPIXuDK7T8qgLRONJKT/qNvz7512E++623ZVnnKnPOyzxp8q7q/fddOpUAV92202XruqFTsPuOaDDaXEaT+uKOBrO"
        "bGNEcxqPEFafkezcnCbOAweI3YK/hEk8pYBkJsclBGcx5cklTcg7fzm5SNkjKSlwanDJ4dLhjLhIi5GQ8WF3REVc5BAnLmLMcbgt"
        "wuGU3adpDicru4U4VEmKeD25VRyWUdjFtTnMsLF+IQ4VXMyzs92t/sJZBMtVTUYcJo4IU3cru9BcqL6yC7m7aoidpVdeKy/fi0NW"
        "2NWQNa1wmZNxOF4jW7tpmNlpia64JcJZcb5MbjOb5ajAvZPyRZzhwmhOxTWu3dXmPE6/wbl66SwXCAaU7gyxc5N7xd3gECp2CJw4"
        "2eS+ubA7u3WHca94wk9d+sCVS8dxVz5zsCcnFdrdC1bdXOL67U5aRbjvfpXhzO4iNxVkvznqTncXuvNXTloGLm+n+81ume7H21f2"
        "n6Qdu+zCqbFOXg39zl9y8c+1k3JhR6f84czs1pY/dktzUi68Qz5wRWa9du2dMLlWn4gUqry7IA71maSnfWMnaVfczV7Yjf2APgLn"
        "C8ZruNT2Q5Jd92N3enLucDkWHNnmdHOx2rz3icn1/Y5+tyBY6BMpcg9t+z1JBMXF3b1LQ+395XAk9zajL4XZcQybG/0M23LBkGK6"
        "08P52270z+FkPO6tRv90V+4vu9GvuX14+sf9mh0/V+vXZnYc+yhuvB/YOdSz/MhgN94Pqvf5CzfeRxwq9NwCU6UFOeovPV9v/iZy"
        "xy8o3VKb9vfffycVLOo="),
    "ht": (227, 47,
        "eNqF1EtuxCAMBmBQFiw5AkehJyupeoBeKdIseowiddEtXTULhPvbzotoMhNpJMJHMjY2MQZXKOb6eoh+foDuEQ71/jxR7XCg6Yg0"
        "GtsuMRtzxNwh8kh7bCecn2Acdywddnn4Dqf0CMMJ5xNa4uGr1EAwIAbkT5OvWJ5NutG4YCi458gEI2bSp+xNQHzhF8ADwYRB+pIM"
        "I+MfFkdq/J8z8mlYIHHGHyCnh3tBi2R3bIpcEeRZhgU5zqTYLCFAroqjdxpX/F4RL+WnHYZTmqPgjUxovg2IYkHexRwYiXF2GxbP"
        "GaVpx+KaQ7yZS8aZ5hXfaDxiXZC71yoOzXGk+DXMXuAUqEPelh3dEYcTDhSOSIp+xY8e8xW6FV2VNnmGtcNyhX7DJohUdG/voSet"
        "iiJ6b2ZEwuaFd0jrKRh2HC2XrGkn9GjxdkHtoQ2rIkmbVLtjLMYLmgWL9u0Jk2LWjt+wCUbFUc+KYMIJUvSC1egpOyGi1ENq6c7n"
        "KxXzDxptORY="),
    "haw": (591, 44,
        "eNrN179u2zAQBnAKGjhy7cZH4aNJQIaMeYS+ioIMGfsIVZEho7WFQFle7juK/xzJRYAWiALEtnzfT7Z0pGil2s0s+G831W/Tkh51"
        "kAe3qr9udpdsOJdohXRVgf0Lv1WluUqaZmXjLUlHLjqRXCctyn0BaVKttKrpC0j0zyWJ0aYo3uqnG9IQ/5Pkh89LOzZGSXWSibvE"
        "NTro9aO0H0cki0RQdBfVSJ4l4yGFkeJAOPGLDajRwXl+4VYTpUIkJNw2xl2iWaSgDAeuJAl71OgwBZFsqBISrbRAug+KnxYpapEQ"
        "niAt+g+nILlGQqKV1l1yfOgrCeFpQ40mTonkq4REK22QeNRNfOgsUZIQTjVFmrYqISESb61EVYpk3nbpkXfu0gyJv0I6Fr9JnaTI"
        "J2kgrqrSaxw2w+FH/spcU6WlSJIo0jflijTzKcnSd5bmkXc90YwaTXci/eokThSJ27pKrkgTS0rwZ7Sy9ToOIr1w0zSSO5JGXNEi"
        "0fMu/YhJCkl65S7KkiQayVTJ+iw5kRQkDDhTpdhJ1ldppGPpniXH4Z/8mms0ali6hFNpKlJsJAtJ43LxBIOaLPEAqlLMEjpzpBOJ"
        "e8/tEmquJRynl8wNSVoI0VYKZ5Itkm4lQ1p6XCR7IulOcsefyUQdxyTJ0K5SPPtME5kjSf5og8TzAZkq0am0HUsBEsIXlrYqvZ1L"
        "62FnjpCiSqMFNVnKo0Uk6qTlWPL4XCqNYNRkKY/gjxLekIP3407OepboXOKE76Thei6oEs90rZRnOkgpwfH9PPFT0tfzU7p+g0ip"
        "pkhbK3Ei2HztpjQf9nOmSDgA5nGpydLUSqu0du6nfWbt5/EkyYTLTtOZ3b1FEq00Jmn6tISEyZKrUnO/E2ncbwK+HS3dPRiJIlm6"
        "YDUBqbkHiyS707rgUqV2XYCEpt9ZevB8E4LUrAt2yWfp4VhCYqSXJGkenTywIDVrFZFkN/d31M0IToFmrTLQU1ppKV9+H5RVV/kB"
        "Mqtac7ghwUvddwFXlN8="),
    "sm": (718, 54,
        "eNrt1z2O3DYUAGAKKtgEoMt0vEJuwCvlAAaowRRb+gi+ilJtmSOYOYHpyixkvbxfiRqtB5t4BwgQC1isNHr6hqLee+I495oNJve2"
        "W1h/QAZor5dHwO0ORuenn/L/Qr7N538ke3D/Bdm5VN1duTsgOUu4r25BpNBusfNxUTkVk7PpuciToD/+UGQdBsqB73Bc44JnIqzO"
        "L6k5mEPz+AnMHDzAojKF+9XleYRlAByIh49NDWCx4nf6ReSZ5LQGmCLOlF/yssuVZS8TLPLMMu4MlAD4v6lBMRHHsMuFZFgjzJGu"
        "+4YD3+TGcpBnI3JhGUMvgEwUuaic8OJdrvJcE8vFUwZs8sJylGkRubKcWF6RYrmqnPHiXW6aUVAiXXeQV5YTD0rlxnJmGYhqZnCF"
        "wHRPnm7kXF8pD7084QNTuUaH13UyfpXIM6cyyRjOMgZfKj50qKntxgh/wKzyL5y0I1yhQv3VJZSvmyylhIdTVJnCRZ79ZRrxVInN"
        "DJKxJFTGzsOfDsDjinivg8k2d51M4SoPE978BR97M4PlfCNToqm8nOQL1lA7yc6dZTq1y76Xw1EezrJXmesdT010yu9yqiZz5Zo8"
        "AoG7nFWWkiEZw0VeuS5EFuNWTr2cj7I0hIOcTOaeoXLa5GWXB+hkKudezieZwjWfCZSJUuNG9r0cjvIAJ9nv8koFx7IawPO9yaGX"
        "41EeVb7ucjA5ca8TOWxy6OTYy+ko+7McTcadq8nxxTEneNrlDKGXA/xlWWdvKwq3/vyEZcuyGrdy6/I516O8Die5aT4PJGuqp62q"
        "DnLt5XKUl7NcVcZ5eV61UtQgucvnVHp5PsrN5GmTi8kjPC8ml5fk3Mtgsgw+nmUKp7YzTw7+NDn3ci58X9+XYyfjLbh3BxnmWeSJ"
        "OtIuc6/DupB5Dv08R5Vr5nm2Llrc7zbP9OEV5upwnql3ldzUEBlKamnBNKV/XW5klTmxA64U5J2y+Gq5kbiAZlSfwKO8GyzjOwWr"
        "guW+UrJVispaKXRoMoazDJR1IJFpqxR+D96V01FOB3lQ2Z9lfndHkV+ubtmx6qbYule3yuuoA+yqm7ujygG+9h3ps8iyM8I3sDWS"
        "vbspHID6M37DSpGfqhq2RqJDlp97+YPIgXdG+CLy2MkYnheSMSUbLfliVcPWdR4P8fTYdyRvHcl2pCNhVdjqi8NToy5acHGLy9Q1"
        "1nHrSLwWlUPn3vera/txMSyyfj4upC086PowcGniguH9cRm/vtGv6Pu/BP799tv+K+CNtzRAeZAMD5Tnh8nTw2T3KHl9mNweJA8v"
        "T/PfsWJO9Q=="),
}


def greeting(code):
    """The greeting as a black and white image, white on black."""
    width, height, data = BITMAPS[code]
    return Image.frombytes("1", (width, height), zlib.decompress(base64.b64decode(data))).convert("L")
