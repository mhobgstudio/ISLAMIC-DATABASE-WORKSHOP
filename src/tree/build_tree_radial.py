#!/usr/bin/env python3
"""
Generates index.html - "Shajarat al-Khalq": a cinematic radial map of creation
as described in the Qur'an and authentic hadith.

Every Qur'an reference is validated against data/Quran_DB.csv at build time.
If any ayah is missing, the build fails loudly instead of shipping a bad link.

Usage:  python3 build_tree.py
"""
import csv
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
QURAN_CSV = os.path.join(ROOT, "data", "Quran_DB.csv")


SHORT = {
    "The Water and the Throne upon it": "Water & the Throne",
    "Water, origin of every living thing": "Water, origin of life",
    "By movement: crawlers, two-legged, four-legged": "By movement",
    "Isma‘il → the Arabs → Muhammad ﷺ": "Isma‘il → Muhammad ﷺ",
    "Ishaq → Ya‘qub → the Twelve Tribes": "Ishaq → Ya‘qub → Tribes",
    "Other descendants named in the narratives": "Other descendants",
    "Madyan and al-Ayka - Shu‘ayb": "Madyan - Shu‘ayb",
    "Ashab al-Rass, Qawm Tubba‘": "ar-Rass, Tubba‘",
    "Iblis's offspring and allies": "Iblis's offspring",
    "Jinn in the service of Sulayman": "Jinn of Sulayman",
    "‘Isa, created without a father": "‘Isa (no father)",
    "Insects and small creatures": "Insects",
    "The great archangels": "Archangels",
    "Its people, and the Hur al-‘Ayn": "Its people, Hur al-‘Ayn",
    "Peoples sent prophets": "Peoples & prophets",
    "Bearers of the Throne": "Throne-bearers",
    "Keepers of Paradise": "Keepers of Jannah",
}


def n(en, ar, note, q=None, h=None, children=None, layer=None):
    return {"en": en, "ar": ar, "note": note, "q": q or [], "h": h or [],
            "short": SHORT.get(en, en), "children": children or [], "layer": layer}


H = lambda book, num, text="": {"book": book, "num": num, "text": text}

TREE = n(
    "All Creation", "الخلق",
    "Allah is the Creator of all things, and He alone is the Creator. Before creation, "
    "nothing existed besides Him. The branches follow a chronological order where the "
    "texts state a sequence, and are grouped by kind where the timing is not revealed.",
    q=[(39, 62, 62), (6, 102, 102)],
    h=[H("Bukhari", 3191, "Allah was, and nothing was before Him."),
       H("Bukhari", 7418)],
    children=[
        n("I · The First Creations", "أوائل المخلوقات",
          "The great realities that precede the visible cosmos. The texts do not give a single "
          "settled order among them; where scholars differ, the node says so.",
          q=[(11, 7, 7)],
          layer=1,
          children=[
              n("The Water and the Throne upon it", "الماء والعرش",
                "The Throne was upon the water before the heavens and the earth were created.",
                q=[(11, 7, 7)], h=[H("Bukhari", 3191)]),
              n("The Pen", "القلم",
                "Commanded to write all that will be until the Day of Judgment. Scholars differ "
                "on whether the Pen or the Throne came first; both are among the first creations.",
                q=[(68, 1, 1), (96, 4, 4)],
                h=[H("Abu Dawud", 4700,
                     "The first thing Allah created was the pen. He said to it: Write. It said: "
                     "What shall I write? He said: Write the decree of all things until the Hour "
                     "is established."),
                   H("Tirmidhi", 2155)]),
              n("The Preserved Tablet", "اللوح المحفوظ",
                "Where the decree is recorded and preserved.",
                q=[(85, 21, 22, )],
                h=[H("Muslim", 2653,
                     "Allah decreed the measures of creation fifty thousand years before He "
                     "created the heavens and the earth.")]),
              n("The Throne", "العرش",
                "The greatest creation we are told of; carried by angels.",
                q=[(9, 129, 129), (69, 17, 17), (40, 7, 7)],
                h=[H("Abu Dawud", 4727,
                     "The distance between the lobe of his ear and his shoulder is a journey of "
                     "seven hundred years.")]),
              n("The Footstool", "الكرسي",
                "It encompasses the heavens and the earth. Scholars differ on its precise nature; "
                "only what the text states is affirmed.",
                q=[(2, 255, 255)]),
          ]),
        n("II · The Seen Cosmos", "عالم الشهادة",
          "The heavens and the earth were created in six days (periods), and the Throne was upon "
          "the water.",
          q=[(7, 54, 54), (11, 7, 7), (25, 59, 59), (57, 4, 4)],
          layer=2,
          children=[
              n("Seven Heavens", "السماوات السبع",
                "Layered, each with its own decreed order.",
                q=[(41, 12, 12), (65, 12, 12), (67, 3, 3), (71, 15, 15)]),
              n("Seven Earths", "الأرضون السبع",
                "Named in the hadith on land unjustly taken; the texts affirm seven earths without "
                "describing them.",
                q=[(65, 12, 12)],
                h=[H("Bukhari", 2452,
                     "Whoever usurps the land of somebody unjustly, his neck will be encircled "
                     "with it down the seven earths."),
                   H("Bukhari", 3198)]),
              n("Sun, Moon and Stars", "الشمس والقمر والنجوم",
                "Each runs in an appointed course. The stars adorn the lowest heaven and are "
                "projectiles against the devils who try to listen.",
                q=[(10, 5, 5), (21, 33, 33), (36, 38, 40), (67, 5, 5), (37, 6, 7)]),
              n("Mountains and Seas", "الجبال والبحار",
                "Mountains as pegs that steady the earth; two seas that meet without transgressing "
                "between them.",
                q=[(78, 7, 7), (16, 15, 15), (55, 19, 20), (25, 53, 53)]),
              n("Water, origin of every living thing", "الماء أصل كل حيّ",
                "Every living thing was made from water.",
                q=[(21, 30, 30), (24, 45, 45), (25, 54, 54)]),
          ]),
        n("III · The Angels", "الملائكة",
          "Created from light. They never disobey Allah and do exactly as commanded. They are not "
          "female, and the Qur'an rejects that claim.",
          q=[(66, 6, 6), (21, 19, 20), (43, 19, 19), (53, 27, 27)],
          h=[H("Muslim", 2996, "The angels were created from light, and the jinn from a smokeless "
                                "flame of fire.")],
          layer=3,
          children=[
              n("Winged angels", "أولو الأجنحة",
                "Some have two, three or four wings, or more; Jibril was seen with six hundred.",
                q=[(35, 1, 1)],
                h=[H("Muslim", 174, "He saw Jibril and he had six hundred wings."),
                   H("Bukhari", 3234)]),
              n("The great archangels", "الملائكة المقرّبون",
                "The three named in the Qur'an and the authentic supplications.",
                children=[
                    n("Jibril", "جبريل",
                      "The Trustworthy Spirit, who brings revelation to the prophets.",
                      q=[(2, 97, 97), (26, 193, 193), (81, 19, 21)], h=[H("Bukhari", 3232)]),
                    n("Mika'il", "ميكائيل",
                      "Charged with provision and rain, by the understanding of the scholars; the "
                      "Qur'an names him alongside Jibril.",
                      q=[(2, 98, 98)]),
                    n("Israfil", "إسرافيل",
                      "Will blow the Trumpet. Named in the Prophet's night supplication.",
                      q=[(39, 68, 68)],
                      h=[H("Muslim", 770, "O Allah, Lord of Jibril, Mika'il and Israfil…")]),
                ]),
              n("Bearers of the Throne", "حملة العرش",
                "Eight on the Day of Judgment.",
                q=[(69, 17, 17), (40, 7, 7)], h=[H("Abu Dawud", 4727)]),
              n("The Angel of Death", "ملك الموت",
                "Takes the souls by Allah's command, with helpers.",
                q=[(32, 11, 11), (6, 61, 61)]),
              n("The Noble Recorders", "الكرام الكاتبون",
                "Two for each person, seated on the right and the left.",
                q=[(82, 10, 12), (50, 17, 18)]),
              n("Guardian angels", "المعقّبات",
                "They protect by Allah's command.",
                q=[(13, 11, 11), (6, 61, 61)]),
              n("Munkar and Nakir", "منكر ونكير",
                "The questioners in the grave. Their names come from a hadith graded hasan; the "
                "deceased hears the footsteps of those leaving.",
                q=[(23, 100, 100)],
                h=[H("Tirmidhi", 1071, "Two angels, black and blue-eyed, come to him. One is called "
                                        "al-Munkar and the other al-Nakir."),
                   H("Bukhari", 1338)]),
              n("Keepers of Hell", "خزنة جهنم",
                "Their chief is Malik; nineteen guards; the Zabaniyah.",
                q=[(43, 77, 77), (74, 30, 31), (96, 18, 18)]),
              n("Keepers of Paradise", "خزنة الجنة",
                "They greet the people of Paradise with peace.",
                q=[(39, 73, 73), (13, 23, 24)]),
              n("Angels of the mountains", "ملائكة الجبال",
                "One was sent to the Prophet ﷺ after Ta'if and offered to crush the two mountains; "
                "he refused.",
                q=[(21, 107, 107)],
                h=[H("Bukhari", 3231, "The angel of the mountains called me and said: O Muhammad, "
                                       "order what you wish.")]),
              n("Angels of remembrance", "ملائكة الذكر",
                "They travel the roads seeking gatherings of dhikr.",
                q=[(33, 41, 41)],
                h=[H("Bukhari", 6408, "Allah has angels who look for those who celebrate the "
                                       "Praises of Allah on the roads and paths."),
                   H("Muslim", 2689)]),
              n("Harut and Marut", "هاروت وماروت",
                "Mentioned in Babylon. Scholars differ on the details; only the Qur'an's statement "
                "is relied on.",
                q=[(2, 102, 102)]),
          ]),
        n("IV · The Jinn", "الجن",
          "Created from smokeless fire, before mankind. Free-willed, with believers and "
          "disbelievers, as with humans.",
          q=[(15, 27, 27), (55, 15, 15), (51, 56, 56)],
          h=[H("Muslim", 2996)],
          layer=3,
          children=[
              n("Believing Jinn", "الجن المسلمون",
                "Some listened to the Qur'an and returned to warn their people.",
                q=[(72, 1, 2), (72, 14, 14), (46, 29, 32)], h=[H("Bukhari", 4921)]),
              n("Unjust Jinn", "القاسطون",
                "Those who turned aside from the straight way.",
                q=[(72, 14, 15)]),
              n("Devils of the Jinn", "شياطين الجن",
                "Whisper and inspire evil into the hearts of men and jinn.",
                q=[(6, 112, 112), (114, 4, 6)],
                children=[
                    n("Iblis", "إبليس",
                      "Was of the jinn, not an angel. He refused to prostrate to Adam out of pride "
                      "and was granted respite until the Day of Judgment.",
                      q=[(18, 50, 50), (2, 34, 34), (7, 12, 15), (15, 31, 35)],
                      children=[
                          n("Iblis's offspring and allies", "ذرية إبليس وأعوانه",
                            "He has offspring and hosts who take him as a patron.",
                            q=[(18, 50, 50), (7, 27, 27)]),
                      ]),
                    n("The ‘Ifrit", "العفريت",
                      "A mighty jinn who offered to bring the throne of Saba'; another tried to "
                      "disrupt the Prophet's prayer.",
                      q=[(27, 39, 39)],
                      h=[H("Bukhari", 461, "A big demon from the jinn came to me last night and "
                                            "tried to interrupt my prayer."),
                         H("Muslim", 541)]),
                    n("The Qarin", "القرين",
                      "A companion jinn assigned to every person, who urges him on.",
                      q=[(50, 23, 23)], h=[H("Muslim", 2814)]),
                ]),
              n("Jinn in the service of Sulayman", "جن سليمان",
                "Made to work for him by Allah's command - building, diving and carrying.",
                q=[(34, 12, 13), (21, 82, 82)]),
              n("Three kinds of jinn", "أصناف الجن",
                "A report divides them into those that fly, those that are snakes and dogs, and "
                "those that settle and travel. Its attribution is discussed by the scholars.",
                h=[H("Tabarani", ""), H("Hakim", "")]),
              n("Food of the Jinn", "طعام الجن",
                "Bones as their provision, and dung for their animals.",
                q=[(72, 9, 9)],
                h=[H("Muslim", 450), H("Tirmidhi", 18,
                     "Do not cleanse yourselves with dung or bones, for indeed they are the "
                     "provision of your brothers among the jinn.")]),
          ]),
        n("V · Mankind", "بنو آدم",
          "From one soul, made into nations and tribes that they may know one another; created in "
          "stages.",
          q=[(4, 1, 1), (49, 13, 13), (23, 12, 14)],
          h=[H("Bukhari", 3208, "The creation of each of you is gathered in his mother's womb - "
                                 "forty days a drop, then a clot, then a lump of flesh.")],
          layer=4,
          children=[
              n("Adam", "آدم",
                "Created directly from clay, the breath of the spirit blown into him, and the "
                "angels prostrated. His height was sixty cubits.",
                q=[(15, 26, 29), (32, 7, 9), (38, 71, 72)],
                layer=4,
                h=[H("Bukhari", 3326, "Allah created Adam, making him sixty cubits tall."),
                   H("Abu Dawud", 4693, "Allah created Adam from a handful which He took from the "
                                        "whole earth; so the children of Adam are in accordance "
                                        "with the earth: some red, some white, some black, and "
                                        "some in between.")],
                children=[
                    n("Hawwa", "حواء",
                      "Created from Adam's soul; the hadith likens woman to a rib - an image of "
                      "care, not of deficiency.",
                      q=[(4, 1, 1), (7, 189, 189)],
                      layer=4,
                      h=[H("Bukhari", 3331, "Treat women kindly, for a woman is created from a "
                                             "rib, and the most curved portion of the rib is its "
                                             "upper portion.")]),
                    n("The two sons of Adam", "هابيل وقابيل",
                      "The first murder, and the first burial taught by a crow.",
                      q=[(5, 27, 31)],
                      layer=4),
                    n("Prophets and Messengers", "الأنبياء والرسل",
                      "124,000 prophets, among them 313 messengers, according to a narration of "
                      "Abu Dharr whose grading scholars differ on. The Qur'an names twenty-five.",
                      q=[(40, 78, 78)],
                      layer=5,
                      h=[H("Ahmad", 21546), H("Ibn Hibban", 361)],
                      children=[
                          n("Idris", "إدريس",
                            "A prophet mentioned in the Qur'an; raised to a high station.",
                            q=[(19, 56, 57), (21, 85, 85)],
                            layer=5),
                          n("Nuh", "نوح",
                            "Preached to his people for a thousand years less fifty; the flood "
                            "came and his line continued through the survivors.",
                            q=[(71, 1, 28), (11, 25, 48), (37, 75, 77)],
                            layer=5,
                            children=[
                                n("The sons of Nuh", "بنو نوح",
                                  "The Qur'an says his descendants alone were made to remain. A "
                                  "narration assigns three branches to Shem, Ham and Japheth, but "
                                  "its grading is disputed and it is not relied on here.",
                                  q=[(37, 77, 77)],
                                  h=[H("Tirmidhi", 3231,
                                       "Sam was the father of the Arabs, Ham the father of the "
                                       "Ethiopians, and Yafith the father of the Romans.")]),
                            ]),
                          n("Peoples sent prophets", "أقوام أُرسل إليهم",
                            "Nations named in the Qur'an, each with its messenger and its end. "
                            "Ordered by the narrative sequence where it is clear; relative timing "
                            "of some peoples is not specified.",
                            layer=5,
                            children=[
                                n("‘Ad - Hud", "عاد",
                                  "A people of great stature who rejected their messenger; destroyed "
                                  "by a barren wind.",
                                  q=[(7, 65, 72), (46, 21, 25), (69, 6, 8)]),
                                n("Thamud - Salih", "ثمود",
                                  "Given the she-camel as a sign; they hamstrung it and were seized.",
                                  q=[(7, 73, 79), (11, 61, 68)]),
                                n("The people of Lut", "قوم لوط",
                                  "Sent Lut, in the time of Ibrahim; they persisted in a thing no "
                                  "people before them had done, and the cities were overturned.",
                                  q=[(7, 80, 84), (11, 77, 83)]),
                                n("Madyan and al-Ayka - Shu‘ayb", "مدين وأصحاب الأيكة",
                                  "Warned against false measure; the Companions of the Thicket were "
                                  "named alongside them.",
                                  q=[(7, 85, 93), (26, 176, 191)]),
                                n("Saba’ - Sheba", "سبأ",
                                  "Given gardens and a sign; they turned aside and the flood of "
                                  "al-‘Arim carried them away.",
                                  q=[(34, 15, 19), (27, 22, 44)]),
                                n("Ashab al-Rass, Qawm Tubba‘", "أصحاب الرس وقوم تُبَّع",
                                  "Peoples mentioned briefly among those destroyed; their place in "
                                  "time is not specified in the texts.",
                                  q=[(25, 38, 38), (44, 37, 37)]),
                            ]),
                          n("Line of Ibrahim", "ذرية إبراهيم",
                            "The Friend of Allah; both Isma‘il and Ishaq descend from him, and "
                            "through them the prophets of two lines.",
                            q=[(2, 124, 135), (14, 35, 41), (37, 100, 113)],
                            layer=6,
                            children=[
                                n("Isma‘il → the Arabs → Muhammad ﷺ", "إسماعيل → العرب → محمد ﷺ",
                                  "Allah chose Kinana from the sons of Isma‘il, Quraysh from Kinana, "
                                  "Banu Hashim from Quraysh, and then the Prophet ﷺ.",
                                  q=[(2, 127, 129), (14, 37, 37)],
                                  h=[H("Muslim", 2276, "Allah chose Kinana from the sons of "
                                                        "Isma‘il, and chose Quraysh from Kinana.")],
                                  layer=6),
                                n("Ishaq → Ya‘qub → the Twelve Tribes", "إسحاق → يعقوب → الأسباط",
                                  "Banu Isra'il; among their prophets were Yusuf, Musa, Harun, "
                                  "Dawud, Sulayman, Zakariyya, Yahya and ‘Isa.",
                                  q=[(2, 136, 136), (7, 160, 160), (12, 6, 6), (19, 49, 58)],
                                  layer=6,
                                  children=[
                                      n("‘Isa, son of Maryam", "عيسى ابن مريم",
                                        "A prophet of Banu Isra'il, a descendant of Adam through "
                                        "Ibrahim and Ishaq; created without a father - like Adam, "
                                        "by the command “Be”.",
                                        q=[(3, 59, 59), (19, 20, 21)]),
                                  ]),
                            ]),
                      ]),
                    n("Other descendants named in the narratives", "ذرية آدم في القصص",
                      "Individuals and groups named in the Qur'an without a full genealogy; all "
                      "are descendants of Adam.",
                      layer=5,
                      children=[
                        n("Ahl al-Kahf", "أهل الكهف",
                          "The youths who slept in the cave; their number is left to Allah.",
                          q=[(18, 9, 26)]),
                        n("Dhul-Qarnayn", "ذو القرنين",
                          "A righteous king given power on earth; he built the barrier.",
                          q=[(18, 83, 98)]),
                        n("Ya’juj and Ma’juj", "يأجوج ومأجوج",
                          "Nations from Adam's offspring, behind the barrier until their release near "
                          "the end of time.",
                          q=[(18, 94, 99), (21, 96, 96)],
                          h=[H("Bukhari", 3348, "Allah will say: O Adam… bring out the people of the "
                                                 "Fire. He will say: How many? It will be said: Out of "
                                                 "every thousand, nine hundred and ninety-nine.")]),
                      ]),
                ]),
          ]),
        n("VI · Animals", "الدواب",
          "Every beast and bird forms nations like mankind, and each glorifies Allah in its own "
          "way.",
          q=[(6, 38, 38), (24, 41, 41), (17, 44, 44)],
          layer=2,
          children=[
              n("By movement: crawlers, two-legged, four-legged", "أصناف الحركة",
                "Allah's own classification in the Qur'an.",
                q=[(24, 45, 45)]),
              n("Livestock", "الأنعام",
                "Camels, cattle, sheep and goats are benefits for people; horses, mules and "
                "donkeys are for riding and adornment.",
                q=[(16, 5, 8), (6, 142, 144), (40, 79, 79)]),
              n("Birds", "الطير",
                "Held aloft by Allah alone; among them the hoopoe of Sulayman and the Ababil.",
                q=[(67, 19, 19), (16, 79, 79), (27, 20, 28), (105, 3, 5)]),
              n("Insects and small creatures", "الحشرات",
                "The ants, the bees, the spider, the locusts and the fly.",
                q=[(27, 18, 18), (16, 68, 68), (29, 41, 41), (7, 133, 133)],
                h=[H("Bukhari", 3319, "An ant bit one of the prophets, so he ordered the ants' "
                                       "dwelling to be burnt; Allah then revealed to him: You have "
                                       "destroyed a nation that glorifies Me."),
                   H("Bukhari", 3320)]),
              n("Sea creatures", "دواب البحر",
                "Fish and the great whale that swallowed Yunus.",
                q=[(5, 96, 96), (37, 139, 148)]),
              n("Dogs", "الكلاب",
                "Named in the Qur'an, and described by the Prophet ﷺ as a species of creature.",
                q=[(18, 18, 18), (18, 22, 22)],
                h=[H("Abu Dawud", 2845, "Were dogs not a species of creature, I would have "
                                         "commanded that they all be killed.")]),
              n("Snakes", "الحيات",
                "Some house snakes may be jinn; the Prophet ﷺ commanded giving them notice "
                "before killing them.",
                q=[(7, 107, 107)],
                h=[H("Muslim", 2236)]),
              n("The Beast of the Earth", "دابة الأرض",
                "One of the major signs of the Hour.",
                q=[(27, 82, 82)],
                h=[H("Muslim", 2901), H("Muslim", 7286)]),
          ]),
        n("VII · Plants and Provision", "النبات والرزق",
          "Gardens, grains, olives, dates and grapes sent down by water.",
          q=[(6, 99, 99), (16, 10, 11), (80, 24, 32)],
          layer=2,
          children=[
              n("The date palm", "النخلة",
                "The Prophet ﷺ likened the believer to a tree whose leaf never falls; the narrator "
                "realised it was the palm.",
                q=[(55, 11, 11)],
                h=[H("Bukhari", 61, "Among the trees there is one whose leaves do not fall, and it "
                                     "is like the believer. It is the date-palm."),
                   H("Muslim", 2811)]),
              n("Olive and fig", "الزيتون والتين",
                "Sworn by in the Qur'an, and the olive as a blessed tree.",
                q=[(95, 1, 1), (23, 20, 20)]),
              n("Fire from the green tree", "نار الشجرة الخضراء",
                "A sign of the One who gives life: fire kindled from a moist, green tree.",
                q=[(36, 80, 80)]),
              n("Zaqqum", "الزقوم",
                "The tree that grows in the root of the Fire.",
                q=[(37, 62, 66), (44, 43, 46)]),
          ]),
        n("VIII · The Unseen Realms", "عالم الغيب",
          "Known only through revelation; nothing is said of them beyond the texts.",
          layer=7,
          children=[
              n("Bayt al-Ma‘mur", "البيت المعمور",
                "The frequented house above the seventh heaven; seventy thousand angels enter it "
                "each day and never return.",
                q=[(52, 4, 4)], h=[H("Bukhari", 3207), H("Muslim", 162)]),
              n("Sidrat al-Muntaha", "سدرة المنتهى",
                "The lote tree at the utmost boundary, where the revelation of the Prophet ﷺ "
                "reached its limit.",
                q=[(53, 14, 16)], h=[H("Muslim", 162)]),
              n("Jannah - Paradise", "الجنة",
                "Already created and prepared for the God-fearing.",
                q=[(3, 133, 133), (55, 46, 46)], h=[H("Bukhari", 2790)],
                children=[
                    n("Its people, and the Hur al-‘Ayn", "أهلها والحور العين",
                      "Believers among mankind and jinn; and the pure companions prepared within.",
                      q=[(55, 72, 72), (56, 22, 23), (55, 56, 56)]),
                ]),
              n("Jahannam - Hellfire", "جهنم",
                "Already created and prepared for the disbelievers. Its fire is far hotter than "
                "worldly fire.",
                q=[(3, 131, 131), (74, 30, 30)],
                h=[H("Bukhari", 3265,
                     "Your ordinary fire is one of seventy parts of the Fire of Hell."),
                   H("Muslim", 2843)]),
              n("Barzakh", "البرزخ",
                "The barrier between death and the resurrection.",
                q=[(23, 100, 100)]),
          ]),
        n("IX · Created in Pairs", "الأزواج",
          "Everything was created in pairs, so that people may reflect.",
          q=[(51, 49, 49), (36, 36, 36), (13, 3, 3)],
          layer=2),
    ],
)


# ---------------------------------------------------------------- hadith text
HADITH_FILES = {
    "Bukhari": "eng-bukhari.json",
    "Muslim": "eng-muslim.json",
    "Abu Dawud": "eng-abudawud.json",
    "Tirmidhi": "eng-tirmidhi.json",
}
HADITH_LOCAL = {
    ("Bukhari", 3191): 3191, ("Bukhari", 7418): 7418,
    ("Bukhari", 3207): 3207, ("Bukhari", 3232): 3232, ("Bukhari", 3234): 3234,
    ("Bukhari", 3231): 3231, ("Bukhari", 3265): 3265, ("Bukhari", 3198): 3198,
    ("Bukhari", 2452): 2452, ("Bukhari", 3326): 3326, ("Bukhari", 3331): 3331,
    ("Bukhari", 1338): 1338, ("Bukhari", 3348): 3348, ("Bukhari", 4921): 4921,
    ("Bukhari", 461): 461, ("Bukhari", 6408): 6408, ("Bukhari", 3319): 3319,
    ("Bukhari", 3320): 3320, ("Bukhari", 61): 61, ("Bukhari", 2790): 2790,
    ("Bukhari", 3208): 3208,
    ("Muslim", 2653): 6749, ("Muslim", 174): 432, ("Muslim", 770): 1811,
    ("Muslim", 450): 1007, ("Muslim", 2901): 7285, ("Muslim", 7286): 7286,
    ("Muslim", 2811): 3691, ("Muslim", 2236): 5840,
    ("Abu Dawud", 4700): 4700, ("Abu Dawud", 4727): 4727, ("Abu Dawud", 4693): 4693,
    ("Abu Dawud", 2845): 2845,
    ("Tirmidhi", 2155): 2155, ("Tirmidhi", 1071): 1071, ("Tirmidhi", 3231): 3231,
    ("Tirmidhi", 18): 18,
}


def load_hadith():
    out = {}
    base = os.path.join(ROOT, 'data', 'hadith')
    for book, fname in HADITH_FILES.items():
        path = os.path.join(base, fname)
        if not os.path.exists(path):
            continue
        data = json.load(open(path, encoding='utf-8'))
        out[book] = {int(h['hadithnumber']): re.sub(r'\s+', ' ', h.get('text', '')).strip()
                     for h in data.get('hadiths', [])}
    return out


HADITHS = load_hadith()


def hadith_text(book, num):
    loc = HADITH_LOCAL.get((book, num))
    if loc is None:
        return ''
    return HADITHS.get(book, {}).get(loc, '')


# ---------------------------------------------------------------- validation
def load_quran():
    rows = {}
    with open(QURAN_CSV, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows[(int(r["surah_no"]), int(r["ayah_no_surah"]))] = r
    return rows


def expand_refs(node, quran, missing):
    out = []
    for s, a, b in node["q"]:
        if b is None:
            b = a
        if b < a:
            b = a
        for ayah in range(a, b + 1):
            key = (s, ayah)
            if key not in quran:
                missing.append((node["en"], f"{s}:{ayah}"))
                continue
            r = quran[key]
            out.append({
                "s": s, "a": ayah,
                "sn": r["surah_name_roman"],
                "sar": r["surah_name_ar"],
                "ar": r["text_ar"],
                "en": re.sub(r"\s+", " ", r["text_en_primary"]).replace("\u2014", ":").strip(),
            })
    node["_verses"] = out
    for c in node["children"]:
        expand_refs(c, quran, missing)


def index_nodes(node, parent, depth, path, counter, branch):
    node["_id"] = counter[0]
    counter[0] += 1
    node["_depth"] = depth
    node["_branch"] = branch if depth > 0 else -1
    node["_path"] = path + [node["_id"]]
    for c in node["children"]:
        index_nodes(c, node, depth + 1, node["_path"], counter,
                    branch if depth >= 1 else len(counter) and
                    sum(1 for _ in []))  # replaced below


def assign_branches(node, branch_idx=-1, depth=0):
    node["_branch"] = branch_idx
    node["_depth"] = depth
    if depth == 1:
        node["_branch"] = branch_idx
    for i, c in enumerate(node["children"]):
        assign_branches(c, i if depth == 0 else branch_idx, depth + 1)


def assign_layers(node, inherited):
    # explicit layer wins; else advance by 1 from parent, capped
    layer = node.get("layer")
    if layer is None:
        layer = inherited
    if layer is not None:
        layer = min(layer, 8)
    node["_layer"] = layer
    for c in node["children"]:
        assign_layers(c, (layer + 1) if layer is not None else None)


def reindex(node, counter, path):
    node["_id"] = counter[0]
    counter[0] += 1
    node["_path"] = path
    for c in node["children"]:
        reindex(c, counter, path + [node["_id"]])


def main():
    quran = load_quran()
    missing = []
    expand_refs(TREE, quran, missing)
    if missing:
        for name, ref in missing:
            print(f"  MISSING  {ref}  <- {name}", file=sys.stderr)
        print(f"\n{len(missing)} references failed validation. Build aborted.", file=sys.stderr)
        return 1

    counter = [0]
    reindex(TREE, counter, [])
    assign_branches(TREE)
    assign_layers(TREE, 0)

    total = counter[0]
    verses = 0
    hadith = 0
    stack = [TREE]
    while stack:
        x = stack.pop()
        verses += len(x["_verses"])
        hadith += len(x["h"])
        stack.extend(x["children"])

    data = json.dumps(TREE, ensure_ascii=False, separators=(",", ":"))

    html_out = HTML_TEMPLATE.replace("__DATA__", data) \
                            .replace("__TOTAL__", str(total)) \
                            .replace("__VERSES__", str(verses)) \
                            .replace("__HADITH__", str(hadith))

    out = os.path.join(HERE, "index.html")
    with open(out, "w", encoding="utf-8") as f:
        f.write(html_out)
    print(f"wrote {out}  ({len(html_out)/1024:.1f} KB)")
    print(f"nodes={total}  verified ayat={verses}  hadith citations={hadith}")
    return 0


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Shajarat al-Khalq - The Family Tree of Creation</title>
<meta name="description" content="Every kind of creation named in the Qur'an and the authentic hadith, as a radial map. References verified against a local Qur'an corpus.">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Amiri:wght@400;700&family=Cormorant+Garamond:ital,wght@0,300;0,400;0,500;0,600;1,300&family=Inter:wght@300;400;500;600&display=swap" rel="stylesheet">
<style>
:root{
  --ink:#04070c; --ink-2:#070d16; --ink-3:#0b1220;
  --gold:#c9a253; --gold-2:#e8cf94; --gold-dim:rgba(201,162,83,.30);
  --gold-faint:rgba(201,162,83,.12);
  --ivory:#ece4d3; --muted:#9a9686; --muted-2:#7b7768;
  --line:rgba(201,162,83,.16);
  --serif:"Cormorant Garamond",Georgia,"Times New Roman",serif;
  --ui:"Inter",system-ui,-apple-system,"Segoe UI",sans-serif;
  --ar:"Amiri","Scheherazade New","Traditional Arabic",serif;
  --panel-w:398px;
  --b0:#c9a253; --b1:#6fa8c7; --b2:#8f7fc4; --b3:#e2d9ae; --b4:#c4715f;
  --b5:#7fae91; --b6:#a8b58c; --b7:#c7a06b; --b8:#9aa7b5;
}
*{box-sizing:border-box}
html,body{height:100%;margin:0;overflow:hidden}
body{
  background:var(--ink);color:var(--ivory);font-family:var(--ui);font-weight:300;
  -webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility;
}
::selection{background:var(--gold-dim);color:#fff}

/* ---------------------------------------------------------- atmosphere */
#stars{position:fixed;inset:0;z-index:0;pointer-events:none}
.glow{
  position:fixed;inset:0;z-index:0;pointer-events:none;
  background:
    radial-gradient(68% 52% at 50% 2%, rgba(201,162,83,.15), transparent 62%),
    radial-gradient(42% 38% at 6% 104%, rgba(46,74,120,.15), transparent 72%),
    radial-gradient(42% 38% at 96% 100%, rgba(120,80,40,.11), transparent 72%),
    linear-gradient(180deg,#04070c 0%,#070d16 46%,#04070c 100%);
}
.pattern{
  position:fixed;inset:-30%;z-index:0;pointer-events:none;opacity:.05;
  background-repeat:repeat;background-size:200px 200px;
  animation:drift 300s linear infinite;
}
@keyframes drift{to{transform:rotate(360deg)}}
.grain{
  position:fixed;inset:0;z-index:1;pointer-events:none;opacity:.04;mix-blend-mode:overlay;
  background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='150' height='150'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='3'/></filter><rect width='150' height='150' filter='url(%23n)'/></svg>");
}
.vignette{position:fixed;inset:0;z-index:1;pointer-events:none;
  background:radial-gradient(118% 88% at 50% 46%,transparent 38%,rgba(0,0,0,.62) 100%)}

/* --------------------------------------------------------------- chrome */
.topbar{
  position:fixed;top:0;left:0;right:0;z-index:20;
  display:flex;align-items:center;gap:18px;
  padding:14px clamp(16px,3vw,30px);
  background:linear-gradient(180deg,rgba(4,7,12,.92),rgba(4,7,12,.55) 70%,transparent);
}
.brand{display:flex;align-items:center;gap:13px;min-width:0}
.crest{width:38px;height:38px;color:var(--gold);flex:0 0 auto;filter:drop-shadow(0 0 14px rgba(201,162,83,.35))}
.brand h1{
  font-family:var(--serif);font-weight:400;font-size:19px;letter-spacing:.06em;
  margin:0;line-height:1.15;color:var(--ivory);white-space:nowrap
}
.brand .ar{
  font-family:var(--ar);font-size:15px;color:var(--gold);letter-spacing:0;
  display:block;margin-top:1px;line-height:1.4
}
.spacer{flex:1}
.searchwrap{position:relative;width:min(340px,42vw)}
.search{
  width:100%;padding:10px 14px 10px 38px;border-radius:2px;
  background:rgba(11,18,32,.72);border:1px solid var(--line);color:var(--ivory);
  font:inherit;font-size:13px;letter-spacing:.02em;outline:none;
  transition:border-color .25s,box-shadow .25s,background .25s;
  -webkit-backdrop-filter:blur(14px);backdrop-filter:blur(14px)
}
.search::placeholder{color:var(--muted-2)}
.search:focus{border-color:var(--gold-dim);box-shadow:0 0 0 3px rgba(201,162,83,.07);background:rgba(11,18,32,.92)}
.searchwrap svg{position:absolute;left:13px;top:50%;transform:translateY(-50%);width:15px;height:15px;color:var(--muted);pointer-events:none}
.results{
  position:absolute;top:calc(100% + 8px);left:0;right:0;z-index:30;
  background:rgba(7,13,22,.97);border:1px solid var(--line);border-radius:2px;
  max-height:min(52vh,420px);overflow:auto;display:none;
  box-shadow:0 24px 60px rgba(0,0,0,.7);-webkit-backdrop-filter:blur(20px);backdrop-filter:blur(20px)
}
.results.on{display:block}
.result{
  display:flex;gap:11px;align-items:baseline;padding:10px 14px;cursor:pointer;
  border-bottom:1px solid rgba(255,255,255,.04);font-size:13px;line-height:1.35
}
.result:last-child{border-bottom:0}
.result:hover,.result.sel{background:rgba(201,162,83,.09)}
.dot{width:7px;height:7px;border-radius:50%;flex:0 0 auto;transform:translateY(-2px)}
.result .r-en{color:var(--ivory)}
.result .r-ar{font-family:var(--ar);color:var(--gold);margin-left:auto;font-size:14px;white-space:nowrap}
.result .r-path{display:block;color:var(--muted-2);font-size:11px;letter-spacing:.03em;margin-top:2px}

/* ---------------------------------------------------------------- stage */
#stage{
  position:fixed;inset:0;z-index:2;cursor:grab;touch-action:none;
  display:block;width:100%;height:100%
}
#stage.dragging{cursor:grabbing}
#world{transform-origin:0 0}
#world.fit-anim{transition:transform .62s cubic-bezier(.22,.68,.14,1)}
.link{fill:none;stroke-linecap:round;transition:opacity .35s,stroke-width .25s}
.node{cursor:pointer;transition:opacity .35s;animation:nodeIn .7s ease both}
@keyframes nodeIn{from{opacity:0}to{opacity:1}}
.node .bubble{transition:r .25s,fill-opacity .25s,stroke-width .25s}
.node .halo{opacity:0;transition:opacity .3s}
.node.sel .halo{animation:pulse 2.6s ease-in-out infinite}
@keyframes pulse{0%,100%{opacity:.13}50%{opacity:.30}}
.node .hit{cursor:pointer}
  .node .orbit-tip{opacity:0;transition:opacity .25s;display:none}
  .node:hover .orbit-tip{opacity:1;display:block}
  .orbit-tooltip
  # orbit-tooltip{position:fixed;pointer-events:none;z-index:1000;background:rgba(0,0,0,.75);color:#f2ecdd;opacity:0;transition:opacity .3s;pointer-events:none}
  .orbit-tip .tip-bg{fill:#04070c;stroke:#c9a253;stroke-width:1;rx:6;ry:6}
  .orbit-tip .tip-txt{fill:#f2ecdd;font-family:var(--serif);font-size:13px;letter-spacing:.045em}
.node:hover .halo,.node.sel .halo{opacity:1}
.node text{pointer-events:none;transition:opacity .3s}
.n-label{font-family:var(--serif);font-size:13px;fill:var(--ivory);letter-spacing:.015em}
.n-ar{font-family:var(--ar);font-size:12.5px;fill:var(--gold);opacity:.92}
.n-lg{transition:opacity .3s}
.n-lg.hid{opacity:0!important}
.node.sel .n-lg.hid,.node.hot .n-lg.hid,.node:hover .n-lg.hid{opacity:1!important}
.node.dim{opacity:.16}
.node.dim:hover{opacity:.55}
.ring{fill:none;stroke:rgba(201,162,83,.10);stroke-width:1;cursor:help}
  .era-tip{opacity:0;transition:opacity .2s;pointer-events:none}
  .era-tip-bg{fill:#04070c;stroke:#c9a253;stroke-width:1;rx:5}
  .era-tip-txt{fill:#f2ecdd;font-family:var(--serif);font-size:12.5px;letter-spacing:.04em}
.ring.major{stroke:rgba(201,162,83,.16);stroke-dasharray:1 7}
.tick{stroke:rgba(201,162,83,.13);stroke-width:1}

.root-label-en{font-family:var(--serif);font-size:25px;fill:var(--ivory);letter-spacing:.1em;text-anchor:middle}
.root-label-ar{font-family:var(--ar);font-size:22px;fill:var(--gold);text-anchor:middle}

/* -------------------------------------------------------------- sidebar */
.legend{
  position:fixed;left:clamp(12px,2vw,26px);bottom:clamp(14px,3vh,30px);z-index:15;
  display:flex;flex-direction:column;gap:1px;max-width:min(300px,44vw)
}
.legend .lg-title{
  font-size:9.5px;letter-spacing:.26em;text-transform:uppercase;color:var(--muted-2);
  margin-bottom:9px;padding-left:2px
}
.lg-item{
  display:flex;align-items:center;gap:9px;padding:4px 8px 4px 4px;cursor:pointer;
  border-radius:2px;font-size:11.5px;letter-spacing:.045em;color:var(--muted);
  background:none;border:0;font-family:var(--ui);text-align:left;line-height:1.35;
  transition:color .22s,background .22s,padding-left .22s
}
.lg-item:hover,.lg-item.on{color:var(--ivory);background:rgba(201,162,83,.075);padding-left:8px}
.lg-item .sw{width:6px;height:6px;border-radius:50%;flex:0 0 auto;box-shadow:0 0 10px currentColor}
.lg-item .lg-ar{font-family:var(--ar);font-size:12px;color:var(--gold);margin-left:auto;opacity:.7}

.controls{
  position:fixed;right:clamp(12px,2vw,26px);bottom:clamp(14px,3vh,30px);z-index:15;
  display:flex;gap:7px
}
.ctl{
  width:38px;height:38px;display:grid;place-items:center;cursor:pointer;
  background:rgba(11,18,32,.76);border:1px solid var(--line);color:var(--muted);
  border-radius:2px;transition:color .22s,border-color .22s,background .22s;
  -webkit-backdrop-filter:blur(14px);backdrop-filter:blur(14px)
}
.ctl:hover{color:var(--gold-2);border-color:var(--gold-dim);background:rgba(15,24,40,.92)}
.ctl.on{color:var(--gold);border-color:var(--gold-dim)}
.ctl svg{width:16px;height:16px}

.crumbs{
  position:fixed;left:50%;transform:translateX(-50%);bottom:clamp(16px,3vh,32px);z-index:14;
  display:flex;align-items:center;gap:6px;font-size:11px;letter-spacing:.07em;
  color:var(--muted-2);max-width:min(560px,52vw);overflow:hidden;white-space:nowrap
}
.crumbs button{
  background:none;border:0;color:var(--muted);font:inherit;cursor:pointer;padding:2px 0;
  transition:color .2s;letter-spacing:.07em
}
.crumbs button:hover{color:var(--gold-2)}
.crumbs button.cur{color:var(--ivory)}
.crumbs .sep{opacity:.4}

/* ---------------------------------------------------------------- panel */
.panel::before{
  content:"";position:absolute;top:0;left:0;right:0;height:1px;
  background:linear-gradient(90deg,transparent,var(--accent,var(--gold)),transparent);opacity:.75
}
.panel{
  position:fixed;top:0;right:0;bottom:0;width:var(--panel-w);z-index:25;
  background:linear-gradient(180deg,rgba(8,14,24,.96),rgba(6,10,18,.985));
  border-left:1px solid var(--line);
  -webkit-backdrop-filter:blur(26px);backdrop-filter:blur(26px);
  transform:translateX(101%);transition:transform .48s cubic-bezier(.22,.68,.14,1);
  display:flex;flex-direction:column;
  box-shadow:-40px 0 90px rgba(0,0,0,.6)
}
.panel.open{transform:translateX(0)}
body.panel-open .topbar{padding-right:calc(var(--panel-w) + 20px)}
body.panel-open .method{right:calc(var(--panel-w) + 26px)}
body.panel-open .controls{right:calc(var(--panel-w) + 26px)}
.topbar,.method,.controls{transition:padding-right .45s cubic-bezier(.22,.68,.14,1),right .45s cubic-bezier(.22,.68,.14,1)}
.panel-scroll{overflow-y:auto;overscroll-behavior:contain;padding:26px 26px 40px;flex:1}
.panel-scroll::-webkit-scrollbar{width:5px}
.panel-scroll::-webkit-scrollbar-thumb{background:rgba(201,162,83,.22)}
.panel-close{
  position:absolute;top:16px;right:16px;width:30px;height:30px;display:grid;place-items:center;
  background:none;border:1px solid transparent;color:var(--muted-2);cursor:pointer;border-radius:2px;
  transition:color .2s,border-color .2s
}
.panel-close:hover{color:var(--gold);border-color:var(--line)}
.eyebrow{
  font-size:9.5px;letter-spacing:.28em;text-transform:uppercase;color:var(--gold);
  display:flex;align-items:center;gap:9px;margin-bottom:14px;padding-right:36px
}
.eyebrow .rule{flex:1;height:1px;background:linear-gradient(90deg,var(--gold-dim),transparent)}
.p-title{
  font-family:var(--serif);font-weight:400;font-size:31px;line-height:1.16;
  letter-spacing:.005em;margin:0 0 6px;color:#f4eee1
}
.p-ar{
  font-family:var(--ar);font-size:25px;line-height:1.6;color:var(--gold-2);
  margin:0 0 18px;direction:rtl;text-align:right
}
.p-note{font-size:13.5px;line-height:1.72;color:#c3bdae;margin:0 0 22px}
.sect-h{
  font-size:9.5px;letter-spacing:.26em;text-transform:uppercase;color:var(--muted-2);
  margin:24px 0 11px;display:flex;align-items:center;gap:10px
}
.sect-h::after{content:"";flex:1;height:1px;background:rgba(255,255,255,.06)}

.src{
  border:1px solid rgba(255,255,255,.055);border-radius:2px;margin-bottom:7px;
  background:rgba(255,255,255,.014);overflow:hidden;transition:border-color .22s
}
.src:hover{border-color:var(--gold-faint)}
.src-head{
  display:flex;align-items:center;gap:9px;padding:9px 11px;cursor:pointer;
  font-size:11.5px;letter-spacing:.05em;color:#b8b2a2;user-select:none
}
.src-head .tag{
  font-size:8.5px;letter-spacing:.16em;text-transform:uppercase;padding:2px 6px;
  border-radius:1px;border:1px solid;flex:0 0 auto
}
.tag.q{color:#7fb8c9;border-color:rgba(111,168,199,.35);background:rgba(111,168,199,.07)}
.tag.h{color:#d3a97b;border-color:rgba(211,169,123,.35);background:rgba(211,169,123,.07)}
.src-head .num{margin-left:auto;color:var(--muted-2);font-size:11px;transition:transform .3s}
.src.open .src-head .num{transform:rotate(90deg)}
.src-body{display:none;padding:0 12px 13px}
.src.open .src-body{display:block}
.ayah-ar{
  font-family:var(--ar);font-size:19px;line-height:2.05;color:#efe6d2;direction:rtl;
  text-align:right;margin:2px 0 9px;padding-top:10px;border-top:1px solid rgba(201,162,83,.11)
}
.ayah-en{font-size:12px;line-height:1.68;color:#a9a494;font-style:italic}
.src-name{font-size:10px;letter-spacing:.13em;color:var(--muted-2);margin-top:8px;text-transform:uppercase}
.hadith-q{font-size:12px;line-height:1.66;color:#b9b3a3;border-left:1px solid var(--gold-dim);padding-left:11px}
.hadith-q .attr{display:block;margin-top:5px;color:var(--muted-2);font-size:10.5px;letter-spacing:.05em;font-style:normal}
.p-actions{display:flex;gap:8px;margin:22px 0 4px;flex-wrap:wrap}
.btn{
  flex:1;min-width:120px;padding:10px 14px;background:rgba(201,162,83,.075);
  border:1px solid var(--gold-dim);color:var(--gold-2);cursor:pointer;border-radius:2px;
  font-family:var(--ui);font-size:10.5px;letter-spacing:.17em;text-transform:uppercase;
  transition:background .22s,border-color .22s,color .22s
}
.btn:hover{background:rgba(201,162,83,.15);border-color:var(--gold);color:#f6e9c9}
.btn.ghost{background:transparent;border-color:rgba(255,255,255,.09);color:var(--muted)}
.btn.ghost:hover{border-color:var(--gold-dim);color:var(--gold-2);background:rgba(201,162,83,.05)}
.childlist{display:flex;flex-direction:column;gap:3px}
.child{
  display:flex;align-items:baseline;gap:10px;padding:8px 10px;cursor:pointer;
  background:none;border:0;border-left:1px solid rgba(255,255,255,.07);
  text-align:left;font-family:var(--ui);transition:border-color .22s,background .22s,padding-left .22s
}
.child:hover{border-left-color:var(--gold);background:rgba(201,162,83,.045);padding-left:13px}
.child .c-en{font-size:12.5px;color:#d6d0c1;line-height:1.4}
.child .c-ar{font-family:var(--ar);font-size:13px;color:var(--gold);margin-left:auto;white-space:nowrap;opacity:.8}
.child .c-n{font-size:10px;color:var(--muted-2);margin-left:6px}

/* -------------------------------------------------------------- overlay */
.intro{
  position:fixed;inset:0;z-index:60;display:grid;place-content:center;text-align:center;
  background:var(--ink);transition:opacity 1.1s ease,visibility 1.1s
}
.intro.gone{opacity:0;visibility:hidden;pointer-events:none}
.intro .b-ar{font-family:var(--ar);font-size:clamp(26px,5vw,42px);color:var(--gold);opacity:0;animation:fadeUp 1.6s .25s forwards}
.intro .b-en{margin-top:16px;font-size:10px;letter-spacing:.4em;text-transform:uppercase;color:var(--muted-2);opacity:0;animation:fadeUp 1.6s .75s forwards}
@keyframes fadeUp{from{opacity:0;transform:translateY(9px)}to{opacity:1;transform:none}}

.hint{
  position:fixed;left:50%;bottom:96px;transform:translateX(-50%);
  z-index:3;pointer-events:none;text-align:center;opacity:0;transition:opacity .8s
}
.hint.show{opacity:1}
.hint div{font-size:10px;letter-spacing:.22em;text-transform:uppercase;color:var(--muted-2)}

.method{
  position:fixed;right:clamp(12px,2vw,26px);top:78px;z-index:14;max-width:246px;
  font-size:10px;line-height:1.7;color:var(--muted-2);text-align:right;
  opacity:.75;pointer-events:none
}
.method b{color:var(--muted);font-weight:400}

@media (max-width:1120px){.crumbs{display:none}}
@media (max-width:900px){
  :root{--panel-w:100%}
  .brand h1{font-size:16px}
  .brand .ar{font-size:13px}
  .crest{width:31px;height:31px}
  .method{display:none}
  .legend{
    left:8px;right:8px;bottom:64px;max-width:none;flex-direction:row;flex-wrap:wrap;
    gap:2px;justify-content:center
  }
  .legend .lg-title{display:none}
  .lg-item{font-size:10px;padding:3px 6px}
  .lg-item .lg-ar{display:none}
  .crumbs{display:none}
  .controls{bottom:14px;right:14px}
  .panel{
    top:auto;height:min(76vh,620px);width:100%;border-left:0;border-top:1px solid var(--line);
    transform:translateY(101%);border-radius:6px 6px 0 0
  }
  .panel.open{transform:translateY(0)}
  .panel-scroll{padding:22px 18px 34px}
  .p-title{font-size:25px}
  .searchwrap{width:min(200px,34vw)}
  .search{padding:8px 10px 8px 32px;font-size:12px}
  .hint{display:none}
  body.panel-open .controls,body.panel-open .legend{opacity:0;pointer-events:none;transition:opacity .3s}
}
@media (prefers-reduced-motion:reduce){
  *{animation-duration:.001ms!important;transition-duration:.001ms!important}
}
</style>
</head>
<body>
<noscript><p style="padding:40px;font-family:Georgia,serif;color:#ece4d3">
This map needs JavaScript. The complete text of every branch is also available in
<em>Family Tree of Creation - Quran and Authentic Hadith.md</em>.</p></noscript>

<canvas id="stars"></canvas>
<div class="glow"></div>
<div class="pattern" id="pattern"></div>
<div class="grain"></div>
<div class="vignette"></div>

<header class="topbar">
  <div class="brand">
    <svg class="crest" viewBox="0 0 64 64" fill="none" aria-hidden="true">
      <g stroke="currentColor" stroke-width="1.1">
        <path d="M32 4l7 12 13-2-2 13 12 7-12 7 2 13-13-2-7 12-7-12-13 2 2-13L2 34l12-7-2-13 13 2z" opacity=".85"/>
        <circle cx="32" cy="32" r="11" opacity=".55"/>
        <circle cx="32" cy="32" r="4.5" opacity=".9"/>
      </g>
    </svg>
    <div>
      <h1>Shajarat al-Khalq</h1>
      <span class="ar">شجرة الخلق</span>
    </div>
  </div>
  <div class="spacer"></div>
  <div class="searchwrap">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true">
      <circle cx="10.5" cy="10.5" r="6.5"/><path d="M15.5 15.5L21 21" stroke-linecap="round"/>
    </svg>
    <input id="q" class="search" type="search" placeholder="Search: Jibril, الجن, ants, 2:255…"
           autocomplete="off" aria-label="Search the tree">
    <div class="results" id="results" role="listbox"></div>
  </div>
</header>

<div class="method" id="method"></div>

<svg id="stage" aria-label="Radial map of creation">
  <g id="world"></g>
</svg>

<div class="hint" id="hint"><div>Scroll to zoom · drag to move</div></div>

<nav class="legend" id="legend" aria-label="Branches"></nav>

<div class="crumbs" id="crumbs"></div>

<div class="controls">
  <button class="ctl" id="zin" title="Zoom in" aria-label="Zoom in">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M12 5v14M5 12h14"/></svg>
  </button>
  <button class="ctl" id="zout" title="Zoom out" aria-label="Zoom out">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M5 12h14"/></svg>
  </button>
  <button class="ctl" id="fit" title="Fit to screen" aria-label="Fit to screen">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg>
  </button>
  <button class="ctl on" id="lab" title="Toggle labels" aria-label="Toggle labels">
    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M4 7h16M4 12h10M4 17h13"/></svg>
  </button>
</div>

<aside class="panel" id="panel" aria-live="polite">
  <button class="panel-close" id="pclose" aria-label="Close">
    <svg viewBox="0 0 24 24" width="15" height="15" fill="none" stroke="currentColor" stroke-width="1.7"><path d="M6 6l12 12M18 6L6 18"/></svg>
  </button>
  <div class="panel-scroll" id="pbody"></div>
</aside>

<div class="intro" id="intro">
  <div class="b-ar">بِسْمِ اللَّهِ الرَّحْمَٰنِ الرَّحِيمِ</div>
  <div class="b-en">In the name of Allah, the Most Compassionate, the Most Merciful</div>
</div>

<script>
const DATA = __DATA__;
const META = {nodes:__TOTAL__, verses:__VERSES__, hadith:__HADITH__};

/* ------------------------------------------------------------ utilities */
const $ = s => document.querySelector(s);
const $$ = s => Array.from(document.querySelectorAll(s));
const clamp = (v,a,b) => Math.max(a, Math.min(b, v));
const BRANCH = ['--b0','--b1','--b2','--b3','--b4','--b5','--b6','--b7','--b8']
  .map(v => getComputedStyle(document.documentElement).getPropertyValue(v).trim());
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;

/* ------------------------------------------------------------- indexing */
const ALL = [];
function walk(node, parent, depth) {
  node.parent = parent;
  node.depth = depth;
  node.uid = ALL.length;
  ALL.push(node);
  node.children.forEach(c => walk(c, node, depth + 1));
}
walk(DATA, null, 0);
const BY_ID = ALL;
const leaves = n => n._leaves ??= (n.children.length
  ? n.children.reduce((a,c) => a + leaves(c), 0) : 1);

// stable branch index
DATA.children.forEach((c,i) => { c.branch = i; (function set(n){ n.branch=i; n.children.forEach(set); })(c); });
DATA.branch = -1;
const colorOf = n => n.branch >= 0 ? BRANCH[n.branch] : BRANCH[0];

/* ---------------------------------------------------------------- layout */
const RING = 148;
const ERAS = [
  {id:0, label:""},
  {id:1, label:"Before heavens & earth"},
  {id:2, label:"Heavens & earth / earthly life"},
  {id:3, label:"Before mankind"},
  {id:4, label:"Adam & early mankind"},
  {id:5, label:"Prophets & nations"},
  {id:6, label:"Ibrahimic line to Muhammad ﷺ"},
  {id:7, label:"The Unseen & the Hour"},
  {id:8, label:"Later / unfolding"},
];
let focus = DATA;
let visible = [];

function layout(root) {
  const out = [];
  const totalLeaves = leaves(root);
  const span = Math.PI * 2 - 0.10;
  const start = -Math.PI / 2 + 0.05;

  (function place(node, a0, a1, d) {
    const a = (a0 + a1) / 2;
    const L = (node._layer != null ? node._layer : (node.layer != null ? node.layer : d));
    const r = L * RING;
    node._a = a; node._r = r; node._L = L;
    node._x = Math.cos(a) * r;
    node._y = Math.sin(a) * r;
    out.push(node);
    const tot = node.children.reduce((s,c) => s + leaves(c), 0) || 1;
    let s = a0;
    node.children.forEach(c => {
      const w = (a1 - a0) * leaves(c) / tot;
      place(c, s, s + w, d + 1);
      s += w;
    });
  })(root, start, start + span, 0);

  visible = out;
  return out;
}

/* ------------------------------------------------------------------ zoom */
const stage = $('#stage'), world = $('#world');
let view = {x: innerWidth/2, y: innerHeight/2, k: 1};
let treeDepth = 0, labelOn = true;

const NODE_REFS = [];
function labelInv() { return 1 / clamp(view.k, 0.42, 1.5); }

function applyView() {
  world.setAttribute('transform',
    `translate(${view.x},${view.y}) scale(${view.k})`);
  const inv = labelInv();
  for (const r of NODE_REFS) {
    if (r.lg) {
      const off = r.lg.dataset.flip === '1' ? -10 : 10;
      r.lg.setAttribute('transform',
        `rotate(${r.rot}) translate(${(off*inv).toFixed(2)},0) scale(${inv.toFixed(3)})`);
    }
    if (r.hit) r.hit.setAttribute('r', (11*inv).toFixed(2));
    if (r.tip) {
      const n = BY_ID[+r.g.dataset.uid];
      const rText = n.depth === 0 ? 34 : (n.depth === 1 ? 30 : 26);
      r.tip.setAttribute('transform', `translate(0,${-rText})`);
      r.tip.innerHTML = `<g transform="translate(0,-6)"><rect class="tip-bg" width="${(n.en.length*7.2)+20}" height="30" rx="6"/><text class="tip-txt" y="21">${esc(n.en)}</text></g>`;
    }
  }
  world.querySelectorAll('.era-group').forEach(tg => {
    const d = +tg.dataset.ring;
    const y = -(d * RING) - 8;
    const s = inv;
    const tx = tg.querySelector('.era-lbl');
    tx.setAttribute('y', y);
    tx.setAttribute('transform', `translate(0,${y}) scale(${s}) translate(0,${-y})`);
    const tip = tg.querySelector('.era-tip');
    tip.setAttribute('transform', `translate(0,${y}) scale(${s}) translate(0,${-y})`);
    const bg = tip.querySelector('rect');
    bg.setAttribute('width', tx.textContent.length * 7.4 + 18);
    bg.setAttribute('height', 26);
  });
  scheduleDeclutter();
}
let dcT;
function scheduleDeclutter() {
  clearTimeout(dcT);
  dcT = setTimeout(declutter, 120);
}
let fitT;
function fit() {
  if (!reduced) {
    world.classList.add('fit-anim');
    clearTimeout(fitT);
    fitT = setTimeout(() => world.classList.remove('fit-anim'), 660);
  }
  fitToContent();
  requestAnimationFrame(declutter);
}

/* Device orientation: keep era labels upright regardless of device tilt */
function eraOrientation() {
  if (window.DeviceOrientationEvent) {
    window.addEventListener('deviceorientation', (e) => {
      const b = e.beta !== null ? e.beta : 0;
      const g = e.gamma !== null ? e.gamma : 0;
      // Clamp and convert to degrees for rotation around center
      const rotate = Math.max(-90, Math.min(90, g));
      world.style.transformOrigin = '50% 50%';
      world.setAttribute('transform', `translate(${view.x},${view.y}) scale(${view.k}) rotate(${rotate},0,0)`);
    });
  }
}

/* Fits the node geometry inside the chrome-safe area, reserving a margin
   for the (screen-constant) labels that run outward from each node. */
function fitToContent() {
  if (!visible.length) return;
  const panel = panelOpen && innerWidth > 900;
  const L = 30, R = innerWidth - (panel ? 428 : 30);
  const T = 88, B = innerHeight - 76;
  const m = innerWidth > 760 ? 62 : 26;
  let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
  for (const n of visible) {
    x0 = Math.min(x0, n._x); x1 = Math.max(x1, n._x);
    y0 = Math.min(y0, n._y); y1 = Math.max(y1, n._y);
  }
  const bw = Math.max(x1 - x0, 1), bh = Math.max(y1 - y0, 1);
  const k = clamp(Math.min((R - L - 2*m) / bw, (B - T - 2*m) / bh), 0.10, 2.2);
  view.k = k;
  view.x = (L + R) / 2 - ((x0 + x1) / 2) * k;
  view.y = (T + B) / 2 - ((y0 + y1) / 2) * k;
  applyView();
  clearTimeout(fitT);
  fitT = setTimeout(declutter, 680);
}

/* ---------------------------------------------------------------- render */
function ribbon(parent, child) {
  const {_x:x0,_y:y0,_r:r0} = parent, {_x:x1,_y:y1,_r:r1} = child;
  const mr = (r0 + r1) / 2;
  const c0x = Math.cos(parent._a) * mr, c0y = Math.sin(parent._a) * mr;
  const c1x = Math.cos(child._a) * mr,  c1y = Math.sin(child._a) * mr;
  return `M${x0.toFixed(1)},${y0.toFixed(1)}C${c0x.toFixed(1)},${c0y.toFixed(1)} ` +
         `${c1x.toFixed(1)},${c1y.toFixed(1)} ${x1.toFixed(1)},${y1.toFixed(1)}`;
}

function labelFor(n) {
  const deg = n._a * 180 / Math.PI;
  let flip = deg > 90 || deg < -90;
  const rot = flip ? deg + 180 : deg;
  const anchor = flip ? 'end' : 'start';
  return {rot, anchor, flip};
}

function render() {
  world.innerHTML = '';

  const ns = 'http://www.w3.org/2000/svg';
  const defs = document.createElementNS(ns,'defs');
  defs.innerHTML = `<radialGradient id="coreGlow">
      <stop offset="0" stop-color="#c9a253" stop-opacity=".17"/>
      <stop offset="45%" stop-color="#c9a253" stop-opacity=".05"/>
      <stop offset="1" stop-color="#c9a253" stop-opacity="0"/></radialGradient>`;
  world.appendChild(defs);
  const maxL = visible.reduce((m,n) => Math.max(m, n._L || 0), 0);
  const core = document.createElementNS(ns,'circle');
  core.setAttribute('r', Math.max(560, maxL*RING*0.55)); core.setAttribute('fill','url(#coreGlow)');
  world.appendChild(core);

  const gRings = document.createElementNS(ns,'g');
  for (let d = 1; d <= maxL; d++) {
    const c = document.createElementNS('http://www.w3.org/2000/svg','circle');
    c.setAttribute('r', d * RING);
    c.setAttribute('class', 'ring' + (d <= 2 ? ' major' : ''));
    gRings.appendChild(c);
    const era = ERAS.find(e => e.id === d);
    if (era && era.label) {
      const tg = document.createElementNS(ns,'g');
      tg.setAttribute('class','era-group');
      tg.dataset.ring = d;
      const t = document.createElementNS(ns,'text');
      t.setAttribute('x', 0);
      t.setAttribute('y', -(d * RING) - 8);
      t.setAttribute('text-anchor', 'middle');
      t.setAttribute('fill', 'rgba(201,162,83,.42)');
      t.setAttribute('font-size', '8.5');
      t.setAttribute('font-family', 'Inter, sans-serif');
      t.setAttribute('letter-spacing', '0.18em');
      t.setAttribute('class', 'era-lbl');
      t.textContent = era.label.toUpperCase();
      tg.appendChild(t);
      const tip = document.createElementNS(ns,'g');
      tip.setAttribute('class','era-tip');
      const bg = document.createElementNS(ns,'rect');
      bg.setAttribute('class','era-tip-bg');
      const tx = document.createElementNS(ns,'text');
      tx.setAttribute('class','era-tip-txt');
      tx.setAttribute('y', 20);
      tx.textContent = era.label.toUpperCase();
      tip.appendChild(bg); tip.appendChild(tx); tg.appendChild(tip);
      tg.addEventListener('mouseenter', () => tip.style.opacity = '1');
      tg.addEventListener('mouseleave', () => tip.style.opacity = '0');
      gRings.appendChild(tg);
    }
  }
  world.appendChild(gRings);

  const gLinks = document.createElementNS('http://www.w3.org/2000/svg','g');
  visible.forEach(n => {
    if (!n.parent || !visible.includes(n.parent)) return;
    const p = document.createElementNS('http://www.w3.org/2000/svg','path');
    p.setAttribute('d', ribbon(n.parent, n));
    p.setAttribute('class','link');
    p.setAttribute('stroke', colorOf(n));
    p.setAttribute('stroke-opacity', n.depth === 1 ? .30 : .17);
    p.setAttribute('stroke-width', n.depth === 1 ? 1.4 : 1);
    gLinks.appendChild(p);
  });
  world.appendChild(gLinks);

  const gNodes = document.createElementNS('http://www.w3.org/2000/svg','g');
  visible.forEach(n => {
    const g = document.createElementNS('http://www.w3.org/2000/svg','g');
    g.setAttribute('class','node');
    g.setAttribute('transform', `translate(${n._x},${n._y})`);
    g.dataset.uid = n.uid;

    const ref = {g, lg: null, hit: null, rot: 0};
    NODE_REFS.push(ref);

    const col = colorOf(n);
    const size = n.depth === 0 ? 0
      : n.depth === 1 ? 11
      : clamp(4.2 + Math.sqrt(leaves(n)) * 1.05, 4.2, 9.5);

    if (size) {
      const halo = document.createElementNS('http://www.w3.org/2000/svg','circle');
      halo.setAttribute('r', size * 3.4); halo.setAttribute('fill', col);
      halo.setAttribute('class','halo'); halo.setAttribute('opacity','.13');
      g.appendChild(halo);

      const b = document.createElementNS('http://www.w3.org/2000/svg','circle');
      b.setAttribute('r', size);
      b.setAttribute('fill', col);
      b.setAttribute('fill-opacity', n.depth === 1 ? .22 : .14);
      b.setAttribute('stroke', col);
      b.setAttribute('stroke-width', n.depth === 1 ? 1.5 : 1);
      b.setAttribute('class','bubble');
      g.appendChild(b);

      const hit = document.createElementNS('http://www.w3.org/2000/svg','circle');
      hit.setAttribute('class','hit');
      hit.setAttribute('r','11');
      hit.setAttribute('fill','transparent');
      g.appendChild(hit);
      ref.hit = hit;
    }

    if (n.depth === 0) {
      const star = document.createElementNS('http://www.w3.org/2000/svg','g');
      star.innerHTML = `<circle r="34" fill="none" stroke="${col}" stroke-opacity=".28"/>
        <circle r="23" fill="none" stroke="${col}" stroke-opacity=".42" stroke-dasharray="1 5"/>
        <circle r="12" fill="none" stroke="${col}" stroke-opacity=".20"/>
        <circle r="4.6" fill="${col}"/>`;
      g.appendChild(star);
      const en = document.createElementNS('http://www.w3.org/2000/svg','text');
      en.setAttribute('class','root-label-en'); en.setAttribute('y','58');
      en.textContent = 'ALL CREATION';
      const ar = document.createElementNS('http://www.w3.org/2000/svg','text');
      ar.setAttribute('class','root-label-ar'); ar.setAttribute('y','84');
      ar.textContent = 'الخلق';
      g.appendChild(en); g.appendChild(ar);
    } else if (labelOn) {
      const {rot, anchor, flip} = labelFor(n);
      const lg = document.createElementNS('http://www.w3.org/2000/svg','g');
      lg.setAttribute('class','n-lg');
      ref.lg = lg; ref.rot = rot; lg.dataset.flip = flip ? '1' : '0';
      const tip = document.createElementNS('http://www.w3.org/2000/svg','g');
      tip.setAttribute('class','orbit-tip');
      tip.style.pointerEvents = 'none';
      g.appendChild(tip);
      ref.tip = tip;
      const isBranch = n.depth === 1;
      const en = document.createElementNS('http://www.w3.org/2000/svg','text');
      en.setAttribute('text-anchor', anchor);
      en.setAttribute('class','n-label');
      en.setAttribute('font-size', isBranch ? 14.5 : (n.depth === 2 ? 12.5 : 11));
      en.setAttribute('fill', isBranch ? '#f2ecdd' : '#d8d2c3');
      en.setAttribute('opacity', n.depth > 2 ? .82 : 1);
      en.textContent = n.short || n.en;
      const ar = document.createElementNS('http://www.w3.org/2000/svg','text');
      ar.setAttribute('y', isBranch ? 17 : 14);
      ar.setAttribute('text-anchor', anchor);
      ar.setAttribute('class','n-ar');
      ar.setAttribute('font-size', isBranch ? 14 : 12.5);
      ar.setAttribute('opacity', n.depth > 2 ? .55 : .9);
      ar.textContent = n.ar;
      lg.appendChild(en); lg.appendChild(ar);
      g.appendChild(lg);
    }
    gNodes.appendChild(g);
  });
  world.appendChild(gNodes);
  applyView();
  requestAnimationFrame(declutter);
}

/* Re-hides labels that would collide in screen space, keeping the most
   important ones (shallow first, then larger subtrees). Re-run on zoom. */
function declutter() {
  const items = [];
  world.querySelectorAll('.node').forEach(g => {
    const lg = g.querySelector('.n-lg');
    if (!lg) return;
    lg.classList.remove('hid');
    items.push({lg, n: BY_ID[+g.dataset.uid]});
  });
  const W = innerWidth, H = innerHeight;
  const safeL = 6, safeR = W - 6, safeT = 62, safeB = H - 8;
  const recs = items.map(i => ({...i, r: i.lg.getBoundingClientRect()}))
    .filter(i => i.r.width > 0)
    .sort((a, b) => (a.n.depth - b.n.depth) || (leaves(b.n) - leaves(a.n)));
  const kept = [];
  for (const it of recs) {
    const r = it.r;
    const outside = r.left < safeL || r.right > safeR || r.top < safeT || r.bottom > safeB;
    const hit = outside || kept.some(k =>
      r.left < k.right + 4 && k.left < r.right + 4 &&
      r.top < k.bottom + 2 && k.top < r.bottom + 2);
    if (hit) it.lg.classList.add('hid'); else kept.push(r);
  }
}

/* --------------------------------------------------------------- focus */
let panelOpen = false;

function rebuild(newFocus) {
  focus = newFocus;
  layout(focus);
  render();
  fit();
  drawCrumbs();
  drawLegendState();
}

function focusNode(n) {
  if (!n) return;
  rebuild(n);
  select(n, {fromFocus:true});
}

/* -------------------------------------------------------------- panel UI */
function esc(s) {
  return String(s).replace(/[&<>"]/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]));
}

function select(n, opts = {}) {
  if (!n) return;
  $$('.node').forEach(g => g.classList.toggle('sel', +g.dataset.uid === n.uid));
  panelOpen = true;
  const wasOpen = panelOpen;
  $('#panel').classList.add('open');
  $('#panel').style.setProperty('--accent', colorOf(n));
  document.body.classList.add('panel-open');
  panelOpen = true;
  if (!wasOpen && innerWidth > 900) { view.x -= 190; applyView(); }
  renderPanel(n);
  if (!opts.silent) history.replaceState(null, '', '#' + slug(n));
}

function slug(n) {
  return n.path ? n.path : ALL.indexOf(n);
}
ALL.forEach(n => {
  n.path = n.en.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '') || 'root';
});
ALL.forEach(n => n.path = n.en.toLowerCase().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'') || 'root');

function renderPanel(n) {
  const col = colorOf(n);
  const branch = n.depth === 0 ? 'Root' :
    (n.branch >= 0 ? DATA.children[n.branch].en : '');
  let h = '';
  h += `<div class="eyebrow"><span style="width:6px;height:6px;border-radius:50%;background:${col};box-shadow:0 0 10px ${col}"></span>
        ${esc(n.depth === 0 ? 'The whole of creation' : branch)}<span class="rule"></span></div>`;
  h += `<h2 class="p-title">${esc(n.en)}</h2>`;
  h += `<p class="p-ar">${esc(n.ar)}</p>`;
  if (n.note) h += `<p class="p-note">${esc(n.note)}</p>`;

  if (n._verses.length) {
    h += `<div class="sect-h">Qur’an · ${n._verses.length} āyah${n._verses.length>1?'s':''}</div>`;
    const groups = {};
    n._verses.forEach(v => (groups[`${v.s}:${v.sn}`] ??= []).push(v));
    Object.values(groups).forEach(g => {
      const first = g[0], last = g[g.length-1];
      const label = first.a === last.a ? `${first.s}:${first.a}` : `${first.s}:${first.a}–${last.a}`;
      h += `<div class="src"><div class="src-head"><span class="tag q">Qur’an</span>
        <span>${esc(label)} · ${esc(first.sn)}</span><span class="num">›</span></div>
        <div class="src-body">`;
      g.forEach(v => {
        h += `<div class="ayah-ar">${esc(v.ar)}</div>
              <div class="ayah-en">${esc(v.en)}</div>`;
      });
      h += `<div class="src-name">Sūrat ${esc(first.sn)} · ${esc(first.sar)}</div></div></div>`;
    });
  }

  if (n.h.length) {
    h += `<div class="sect-h">Hadith · ${n.h.length} citation${n.h.length>1?'s':''}</div>`;
    n.h.forEach(x => {
      const num = x.num ? ` ${x.num}` : '';
      h += `<div class="src"><div class="src-head"><span class="tag h">Hadith</span>
        <span>${esc(x.book)}${esc(num)}</span><span class="num">›</span></div>
        <div class="src-body">`;
      if (x.text) h += `<div class="hadith-q">“${esc(x.text)}”<span class="attr">- ${esc(x.book)}${esc(num)}</span></div>`;
      else h += `<div class="hadith-q" style="border-left-color:rgba(255,255,255,.1)">Cited for this point - see the printed edition for the full wording.<span class="attr">- ${esc(x.book)}${esc(num)}</span></div>`;
      h += `</div></div>`;
    });
  }

  if (n.children.length) {
    h += `<div class="sect-h">Continues into · ${n.children.length}</div><div class="childlist">`;
    n.children.forEach(c => {
      h += `<button class="child" data-go="${c.uid}">
        <span class="c-en">${esc(c.en)}</span>
        ${c.children.length ? `<span class="c-n">${c.children.length}</span>` : ''}
        <span class="c-ar">${esc(c.ar)}</span></button>`;
    });
    h += `</div>`;
  }

  h += `<div class="p-actions">
    <button class="btn" data-focus="${n.uid}">${n === focus ? 'Recentre' : 'Focus this branch'}</button>
    ${n.parent ? `<button class="btn ghost" data-go="${n.parent.uid}">Return to ${esc(n.parent.short.replace(/^[IVX]+ · /,''))}</button>` : ''}
  </div>`;
  h += `<div class="sect-h">Method</div>
    <p class="p-note" style="font-size:11.5px;color:#8a8778;line-height:1.75">
    Order: chronological where the Qur’an and authentic hadith state a sequence; grouped by kind
    where timing is not revealed. Hadith numbers follow the standard printed numbering
    (Bukhārī - Fatḥ al-Bārī; Muslim - ʿAbd al-Bāqī; Abū Dāwūd; Tirmidhī; Musnad Aḥmad).
    Editions differ by a few numbers - check your own copy. Where scholars differ on a point or a
    grading, the node says so. Nothing is added beyond what the texts state: the unseen is known
    only through revelation.</p>`;

  const body = $('#pbody');
  body.innerHTML = h;
  body.scrollTop = 0;
  body.querySelectorAll('.src-head').forEach(el =>
    el.onclick = () => el.parentElement.classList.toggle('open'));
  body.querySelectorAll('[data-go]').forEach(el =>
    el.onclick = () => go(BY_ID[+el.dataset.go]));
  body.querySelectorAll('[data-focus]').forEach(el =>
    el.onclick = () => { const t = BY_ID[+el.dataset.focus]; focusNode(t); });
}

function go(n) {
  if (!n) return;
  if (!visible.includes(n)) {
    let a = n;
    while (a && !visible.includes(a)) a = a.parent;
    rebuild(a || DATA);
  }
  select(n);
  const g = $$('.node').find(el => +el.dataset.uid === n.uid);
  if (g) g.classList.add('hot');
}

/* ------------------------------------------------------------- breadcrumb */
function chain(n) {
  const out = [];
  let x = n;
  while (x) { out.unshift(x); x = x.parent; }
  return out;
}
function drawCrumbs() {
  const c = $('#crumbs');
  const path = chain(focus);
  c.innerHTML = path.map((n,i) =>
    `<button class="${i === path.length-1 ? 'cur' : ''}" data-cr="${n.uid}">${
      i === 0 ? 'All Creation' : esc((n.short || n.en).replace(/^[IVX]+ · /, ''))
    }</button>${i < path.length-1 ? '<span class="sep">›</span>' : ''}`
  ).join('');
  c.querySelectorAll('[data-cr]').forEach(b =>
    b.onclick = () => focusNode(BY_ID[+b.dataset.cr]));
}

/* ----------------------------------------------------------------- legend */
function drawLegend() {
  const box = $('#legend');
  box.innerHTML = `<div class="lg-title">Branches</div>` + DATA.children.map((b,i) =>
    `<button class="lg-item" data-br="${i}">
      <span class="sw" style="background:${BRANCH[i]};color:${BRANCH[i]}"></span>
      <span>${esc(b.en.replace(/^[IVX]+ · /,''))}</span>
      <span class="lg-ar">${esc(b.ar)}</span>
    </button>`).join('');
  box.querySelectorAll('[data-br]').forEach(el =>
    el.onclick = () => focusNode(DATA.children[+el.dataset.br]));
}
function drawLegendState() {
  $$('.lg-item').forEach(el => el.classList.toggle('on',
    focus.depth === 1 && +el.dataset.br === focus.branch));
}

/* ----------------------------------------------------------------- search */
const norm = t => t.toLowerCase().replace(/[’'`‘]/g, '');
const idx = ALL.map(n => ({
  uid: n.uid,
  en: norm(n.en.replace(/^[IVX]+ · /, '')), ar: n.ar, note: norm(n.note || ''),
  kids: norm(n.children.map(c => c.en).join(' ')),
  refs: norm(n._verses.map(v => `${v.s}:${v.a}`).join(' ') + ' ' +
             n.h.map(x => `${x.book} ${x.num}`).join(' '))
}));
function wordMatch(q) {
  try {
    return new RegExp('(^|[^\\p{L}\\p{N}])' + q.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'), 'u');
  } catch (e) { return null; }
}
function score(x, q) {
  const re = wordMatch(q);
  const hit = t => re ? re.test(t) : t.includes(q);
  let s = 0;
  if (x.en === q || x.ar === q) s += 110;
  else if (hit(x.en) || hit(x.ar)) s += 34;
  if (x.en.startsWith(q) || x.ar.startsWith(q)) s += 10;
  if (hit(x.kids)) s += 8;
  if (hit(x.note)) s += 5;
  if (x.refs.includes(q)) s += 12;
  if (s > 0) {
    s += Math.max(0, 12 - Math.floor(x.en.length / 4));   // shorter names are more specific
    s -= BY_ID[x.uid].depth * 2;                            // prefer the branch entry point
  }
  return s;
}
const results = $('#results'), qInput = $('#q');
let selIdx = 0, hits = [];

function search(v) {
  const q = norm(v.trim());
  if (!q) { results.classList.remove('on'); hits = []; return; }
  hits = idx.map(x => ({x, s: score(x, q)}))
            .filter(h => h.s > 0)
            .sort((a,b) => b.s - a.s || BY_ID[a.x.uid].depth - BY_ID[b.x.uid].depth)
            .slice(0, 9).map(h => h.x);
  selIdx = 0;
  if (!hits.length) {
    results.innerHTML = `<div class="result" style="cursor:default;color:#5d5c54">
      Nothing found. Try “jinn”, “جبريل”, “ant”, or a reference like 2:255.</div>`;
    results.classList.add('on'); return;
  }
  results.innerHTML = hits.map((x,i) => {
    const n = BY_ID[x.uid];
    const col = colorOf(n);
    const p = chain(n).slice(0,-1).map(a => a.short.replace(/^[IVX]+ · /,'')).join(' › ');
    return `<div class="result${i===0?' sel':''}" data-r="${x.uid}" role="option">
      <span class="dot" style="background:${col};color:${col}"></span>
      <span><span class="r-en">${esc(n.en)}</span>
      <span class="r-path">${esc(p || 'Root')}</span></span>
      <span class="r-ar">${esc(n.ar)}</span></div>`;
  }).join('');
  results.classList.add('on');
  results.querySelectorAll('[data-r]').forEach(el =>
    el.onclick = () => pick(+el.dataset.r));
}
function pick(uid) {
  results.classList.remove('on');
  qInput.value = '';
  qInput.blur();
  go(BY_ID[uid]);
}
qInput.addEventListener('input', e => search(e.target.value));
qInput.addEventListener('keydown', e => {
  if (e.key === 'Escape') { qInput.blur(); results.classList.remove('on'); }
  if (!hits.length) return;
  if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
    e.preventDefault();
    selIdx = clamp(selIdx + (e.key === 'ArrowDown' ? 1 : -1), 0, hits.length-1);
    results.querySelectorAll('.result').forEach((r,i) => r.classList.toggle('sel', i === selIdx));
  }
  if (e.key === 'Enter') pick(hits[selIdx].uid);
});
document.addEventListener('click', e => {
  if (!e.target.closest('.searchwrap')) results.classList.remove('on');
});

/* -------------------------------------------------------------- gestures */
let drag = null;
stage.addEventListener('pointerdown', e => {
  if (e.button !== 0 && e.pointerType === 'mouse') return;
  world.classList.remove('fit-anim');
  drag = {x: e.clientX, y: e.clientY, vx: view.x, vy: view.y, moved: 0};
  stage.setPointerCapture(e.pointerId);
});
stage.addEventListener('pointermove', e => {
  if (!drag) return;
  const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
  drag.moved = Math.max(drag.moved, Math.hypot(dx, dy));
  if (drag.moved > 4) stage.classList.add('dragging');
  view.x = drag.vx + dx; view.y = drag.vy + dy;
  applyView();
});
const nodeAt = (x, y) => {
  const el = document.elementFromPoint(x, y);
  return el && el.closest ? el.closest('.node') : null;
};
stage.addEventListener('pointerup', e => {
  stage.classList.remove('dragging');
  const hitNode = drag && drag.moved < 5 ? nodeAt(e.clientX, e.clientY) : null;
  if (hitNode) {
    go(BY_ID[+hitNode.dataset.uid]);
  } else if (drag && drag.moved < 5) {
    // click on empty space closes the panel
    panelOpen = false; $('#panel').classList.remove('open');
    document.body.classList.remove('panel-open');
    if (innerWidth > 900) { view.x += 190; applyView(); }
  }
  drag = null;
});
stage.addEventListener('dblclick', e => {
  const g = nodeAt(e.clientX, e.clientY);
  if (g) focusNode(BY_ID[+g.dataset.uid]);
});
stage.addEventListener('wheel', e => {
  e.preventDefault();
  const rect = stage.getBoundingClientRect();
  const mx = e.clientX - rect.left, my = e.clientY - rect.top;
  const wx = (mx - view.x) / view.k, wy = (my - view.y) / view.k;
  const f = Math.exp(-e.deltaY * 0.0016);
  view.k = clamp(view.k * f, 0.18, 3.2);
  view.x = mx - wx * view.k; view.y = my - wy * view.k;
  applyView();
}, {passive: false});

let pinch = null;
stage.addEventListener('touchstart', e => {
  if (e.touches.length === 2) {
    const [a,b] = e.touches;
    pinch = {d: Math.hypot(a.clientX-b.clientX, a.clientY-b.clientY), k: view.k};
  }
}, {passive: true});
stage.addEventListener('touchmove', e => {
  if (e.touches.length === 2 && pinch) {
    const [a,b] = e.touches;
    const d = Math.hypot(a.clientX-b.clientX, a.clientY-b.clientY);
    view.k = clamp(pinch.k * d / pinch.d, 0.18, 3.2);
    applyView();
  }
}, {passive: true});

/* ---------------------------------------------------------------- chrome */
$('#zin').onclick = () => { view.k = clamp(view.k*1.22, .18, 3.2); applyView(); };
$('#zout').onclick = () => { view.k = clamp(view.k/1.22, .18, 3.2); applyView(); };
$('#fit').onclick = () => { rebuild(focus); };
$('#lab').onclick = e => {
  labelOn = !labelOn;
  e.currentTarget.classList.toggle('on', labelOn);
  render(); applyView();
};
$('#pclose').onclick = () => {
  panelOpen = false; $('#panel').classList.remove('open');
  document.body.classList.remove('panel-open');
  if (innerWidth > 900) { view.x += 190; applyView(); }
};
document.addEventListener('keydown', e => {
  if (e.target.tagName === 'INPUT') return;
  if (e.key === 'Escape') {
    if (panelOpen) { $('#pclose').click(); }
    else if (focus.parent) { focusNode(focus.parent); }
  }
  if (e.key === '+' || e.key === '=') $('#zin').click();
  if (e.key === '-') $('#zout').click();
  if (e.key === 'ArrowLeft' && focus.parent) focusNode(focus.parent);
  if (e.key === 'ArrowRight' && focus.children.length) focusNode(focus.children[0]);
});

/* ----------------------------------------------------------------- stars */
(function stars() {
  const cv = $('#stars'), ctx = cv.getContext('2d');
  let pts = [], raf = 0;
  function size() {
    const d = Math.min(devicePixelRatio || 1, 2);
    cv.width = innerWidth * d; cv.height = innerHeight * d;
    cv.style.width = innerWidth+'px'; cv.style.height = innerHeight+'px';
    ctx.setTransform(d,0,0,d,0,0);
    const count = Math.round(innerWidth * innerHeight / 7000);
    pts = Array.from({length: count}, () => ({
      x: Math.random()*innerWidth, y: Math.random()*innerHeight,
      r: Math.random()*1.05 + .22, p: Math.random()*Math.PI*2,
      s: .0004 + Math.random()*.0013
    }));
  }
  function draw(t) {
    ctx.clearRect(0,0,innerWidth,innerHeight);
    for (const p of pts) {
      const a = .18 + .5 * (0.5 + 0.5*Math.sin(p.p + t*p.s));
      ctx.beginPath(); ctx.arc(p.x, p.y, p.r, 0, 6.2832);
      ctx.fillStyle = `rgba(232,224,205,${a.toFixed(3)})`; ctx.fill();
    }
    raf = requestAnimationFrame(draw);
  }
  size();
  if (reduced) { draw(0); cancelAnimationFrame(raf); }
  else raf = requestAnimationFrame(draw);
  addEventListener('resize', () => { size(); if (reduced) draw(0); });
})();

/* -------------------------------------------------------------- pattern */
$('#pattern').style.backgroundImage =
  `url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='200' height='200' viewBox='0 0 200 200'><g fill='none' stroke='%23c9a253' stroke-width='.7'><path d='M100 10l26 64 64 26-64 26-26 64-26-64-64-26 64-26z'/><circle cx='100' cy='100' r='42'/><circle cx='100' cy='100' r='62'/><path d='M0 100h200M100 0v200'/><path d='M29 29l142 142M171 29L29 171' opacity='.5'/></g></svg>")`;

/* ------------------------------------------------------------------ boot */
function boot() {
  drawLegend();
  layout(DATA);
  render();
  fit();
  drawCrumbs();

  const m = $('#method');
  m.innerHTML = `<b>${META.nodes}</b> nodes · <b>${META.verses}</b> āyāt verified ·
    <b>${META.hadith}</b> hadith citations<br>Concentric rings mark chronological eras
    where the texts state a sequence.<br>Qur’anic text from a local corpus; hadith
    numbering per the standard printed editions.`;

  if (location.hash) {
    const h = decodeURIComponent(location.hash.slice(1));
    const t = ALL.find(n => n.path === h) || ALL.find(n => n.path.startsWith(h) && h.length > 2);
    if (t) { rebuild(t); select(t, {silent:true}); }
  }
  setTimeout(() => $('#intro').classList.add('gone'), reduced ? 200 : 1500);
  setTimeout(() => { if (!panelOpen) $('#hint').classList.add('show'); }, 2100);
  setTimeout(() => $('#hint').classList.remove('show'), 6500);
}
boot();

let rt;
addEventListener('resize', () => {
  clearTimeout(rt);
  rt = setTimeout(() => {
    fit();
  }, 180);
});
</script>
</body>
</html>
"""

if __name__ == "__main__":
    sys.exit(main())
