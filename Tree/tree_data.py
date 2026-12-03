#!/usr/bin/env python3
"""Content model for the vertical family tree of creation.

Structure: a root, then eight chronological eras running top to bottom. Every
entry belongs to exactly one era, so a node never appears above something that
came before it. Where the texts state a descent (Adam to his children, Ibrahim
to Ishaq and Isma'il, and so on) the child sits under its ancestor; where the
texts only establish order and not descent, the era band carries that meaning.

Every Qur'an reference is a (surah, first ayah, last ayah) tuple and is checked
against Quran_DB.csv at build time. Every hadith reference carries the book and
the number in that book's own numbering.

No content here is paraphrased into new doctrine: the notes summarise what the
cited verse or report says, and name scholarly disagreement where it exists.
"""


def N(en, ar, note, era, q=None, h=None, children=None, short=None):
    return {
        "en": en,
        "ar": ar,
        "note": note,
        "era": era,
        "q": q or [],
        "h": h or [],
        "short": short or en,
        "children": children or [],
    }


def H(book, num, text=""):
    return {"book": book, "num": num, "text": text}


ERAS = [
    {
        "n": 0,
        "title": "All Creation",
        "ar": "الخلق",
        "span": "before all things",
        "note": "Allah is the Creator of everything and the only Creator. Before "
                "creation nothing existed besides Him. The eras below follow the "
                "sequence the texts state; where they establish order but not "
                "descent, the band itself carries the order.",
    },
    {
        "n": 1,
        "title": "Before the Heavens and the Earth",
        "ar": "قبل خلق السماوات والأرض",
        "span": "the first realities",
        "note": "The great realities that precede the visible cosmos. The texts do "
                "not settle a single order among them; where scholars differ, the "
                "entry says so instead of choosing for them.",
    },
    {
        "n": 2,
        "title": "The Heavens and the Earth",
        "ar": "السماوات والأرض",
        "span": "the cosmos and its provision",
        "note": "The heavens and the earth were created in six periods while the "
                "Throne was upon the water. This era holds the cosmos, the earth "
                "with what was spread on it, and the living kinds that share it "
                "with mankind.",
    },
    {
        "n": 3,
        "title": "Before Mankind",
        "ar": "قبل بني آدم",
        "span": "angels and jinn",
        "note": "The created beings who came before Adam: the angels from light "
                "and the jinn from smokeless fire. Both are addressed by the same "
                "revelation, and both will be gathered.",
    },
    {
        "n": 4,
        "title": "Adam and Early Mankind",
        "ar": "آدم وأوائل البشر",
        "span": "the first man and his house",
        "note": "Adam was created from clay, the spirit was breathed into him, and "
                "the angels prostrated. His wife was created from him, and from the "
                "two of them came the whole of mankind.",
    },
    {
        "n": 5,
        "title": "Prophets and Nations",
        "ar": "الأنبياء والأمم",
        "span": "messengers and the peoples sent to them",
        "note": "Every nation was sent a messenger in its own tongue. This era "
                "holds the peoples named in the Qur'an with the messenger sent to "
                "them, and the reports of what became of them.",
    },
    {
        "n": 6,
        "title": "The Ibrahimic Line to Muhammad \u0635\u0644\u0649 \u0627\u0644\u0644\u0647 \u0639\u0644\u064a\u0647 \u0648\u0633\u0644\u0645",
        "ar": "ذرية إبراهيم إلى محمد \u0635\u0644\u0649 \u0627\u0644\u0644\u0647 \u0639\u0644\u064a\u0647 \u0648\u0633\u0644\u0645",
        "span": "the two lines of Ibrahim",
        "note": "Ibrahim is the Friend of Allah, and both lines of prophethood run "
                "through his two sons: Isma'il to the Arabs and Muhammad, and Ishaq "
                "to Ya'qub and the tribes of Isra'il.",
    },
    {
        "n": 7,
        "title": "The Unseen and the Hour",
        "ar": "الغيب والساعة",
        "span": "what is prepared and what is promised",
        "note": "What is known only by revelation: the realms above, what is already "
                "prepared for the righteous and the wrongdoers, the barrier after "
                "death, and the signs that precede the Hour.",
    },
    {
        "n": 8,
        "title": "The Unfolding",
        "ar": "ما بعد ذلك",
        "span": "the Hour and what follows it",
        "note": "The trumpet, the raising of the dead, the gathering, the reckoning, "
                "the bridge and the final abode. Each entry states only what its "
                "verse states.",
    },
]


TREE = N(
    "All Creation", "\u0627\u0644\u062e\u0644\u0642",
    "Allah is the Creator of all things, and He alone is the Creator. Before "
    "creation, nothing existed besides Him.",
    era=0,
    q=[(57, 3, 3), (39, 62, 62), (6, 102, 102)],
    children=[
        # ------------------------------------------------------------------ era 1
        N("The Water and the Throne upon it", "\u0627\u0644\u0645\u0627\u0621 \u0648\u0627\u0644\u0639\u0631\u0634",
          "The Throne was upon the water before the heavens and the earth were created.",
          era=1, q=[(11, 7, 7)]),
        N("The Pen", "\u0627\u0644\u0642\u0644\u0645",
          "Commanded to write all that will be until the Day of Judgment. Scholars "
          "differ on whether the Pen or the Throne came first; both are among the "
          "first creations.",
          era=1, q=[(68, 1, 1), (96, 4, 4)],
          h=[H("tirmidhi", 2155,
               "The first thing Allah created was the pen. He said to it: Write. It "
               "said: What shall I write? He said: Write the decree of all things "
               "until the Hour is established.")]),
        N("The Preserved Tablet", "\u0627\u0644\u0644\u0648\u062d \u0627\u0644\u0645\u062d\u0641\u0648\u0638",
          "Where the decree is recorded and preserved.",
          era=1, q=[(85, 21, 22)],
          h=[H("muslim", 2653,
               "Allah decreed the measures of creation fifty thousand years before "
               "He created the heavens and the earth.")]),
        N("The Throne", "\u0627\u0644\u0639\u0631\u0634",
          "The greatest creation we are told of, carried by angels.",
          era=1, q=[(9, 129, 129), (69, 17, 17), (40, 7, 7)],
          h=[H("abudawud", 4727,
               "The distance between the lobe of his ear and his shoulder is a "
               "journey of seven hundred years.")]),
        N("The Footstool", "\u0627\u0644\u0643\u0631\u0633\u064a",
          "It encompasses the heavens and the earth. Scholars differ on its precise "
          "nature; only what the text states is affirmed.",
          era=1, q=[(2, 255, 255)]),

        # ------------------------------------------------------------------ era 2
        N("Seven Heavens", "\u0627\u0644\u0633\u0645\u0627\u0648\u0627\u062a \u0627\u0644\u0633\u0628\u0639",
          "Layered, each with its own decreed order.",
          era=2, q=[(41, 12, 12), (65, 12, 12), (67, 3, 3), (71, 15, 15)]),
        N("Seven Earths", "\u0627\u0644\u0623\u0631\u0636\u0648\u0646 \u0627\u0644\u0633\u0628\u0639",
          "Affirmed in the texts without a description of them.",
          era=2, q=[(65, 12, 12)],
          h=[H("bukhari", 2452,
               "Whoever usurps the land of somebody unjustly, his neck will be "
               "encircled with it down the seven earths.")]),
        N("Sun, Moon and Stars", "\u0627\u0644\u0634\u0645\u0633 \u0648\u0627\u0644\u0642\u0645\u0631 \u0648\u0627\u0644\u0646\u062c\u0648\u0645",
          "Each runs in an appointed course. The stars adorn the lowest heaven and "
          "are projectiles against the devils who try to listen.",
          era=2, q=[(10, 5, 5), (21, 33, 33), (36, 38, 40), (67, 5, 5), (37, 6, 7)]),
        N("Mountains and Seas", "\u0627\u0644\u062c\u0628\u0627\u0644 \u0648\u0627\u0644\u0628\u062d\u0627\u0631",
          "Mountains as pegs that steady the earth; two seas that meet without "
          "transgressing between them.",
          era=2, q=[(78, 7, 7), (16, 15, 15), (55, 19, 20), (25, 53, 53)]),
        N("Water, origin of every living thing", "\u0627\u0644\u0645\u0627\u0621 \u0623\u0635\u0644 \u0643\u0644 \u062d\u064a",
          "Every living thing was made from water.",
          era=2, short="Water, origin of life",
          q=[(21, 30, 30), (24, 45, 45), (25, 54, 54)]),
        N("Plants and Provision", "\u0627\u0644\u0646\u0628\u0627\u062a \u0648\u0627\u0644\u0631\u0632\u0642",
          "Gardens, grains, olives, dates and grapes sent down by water.",
          era=2, q=[(6, 99, 99), (16, 10, 11), (80, 24, 32)],
          children=[
              N("The date palm", "\u0627\u0644\u0646\u062e\u0644\u0629",
                "The Prophet \u0635\u0644\u0649 \u0627\u0644\u0644\u0647 \u0639\u0644\u064a\u0647 \u0648\u0633\u0644\u0645 "
                "likened the believer to a tree whose leaf never falls, and the "
                "narrator realised it was the palm.",
                era=2, q=[(55, 11, 11)],
                h=[H("bukhari", 61,
                     "Among the trees there is one whose leaves do not fall, and it "
                     "is like the believer. It is the date-palm.")]),
              N("Olive and fig", "\u0627\u0644\u0632\u064a\u062a\u0648\u0646 \u0648\u0627\u0644\u062a\u064a\u0646",
                "Sworn by in the Qur'an, and the olive as a blessed tree.",
                era=2, q=[(95, 1, 1), (23, 20, 20)]),
              N("Fire from the green tree", "\u0646\u0627\u0631 \u0627\u0644\u0634\u062c\u0631\u0629 \u0627\u0644\u062e\u0636\u0631\u0627\u0621",
                "A sign of the One who gives life: fire kindled from a moist, green tree.",
                era=2, q=[(36, 80, 80)]),
              N("Zaqqum", "\u0627\u0644\u0632\u0642\u0648\u0645",
                "The tree that grows in the root of the Fire.",
                era=2, q=[(37, 62, 66), (44, 43, 46)]),
          ]),
        N("Animals", "\u0627\u0644\u062f\u0648\u0627\u0628",
          "Every beast and bird forms nations like mankind, and each glorifies "
          "Allah in its own way.",
          era=2, q=[(6, 38, 38), (24, 41, 41), (17, 44, 44)],
          children=[
              N("By movement: crawlers, two-legged, four-legged", "\u0623\u0635\u0646\u0627\u0641 \u0627\u0644\u062d\u0631\u0643\u0629",
                "Allah's own classification in the Qur'an.",
                era=2, short="By movement", q=[(24, 45, 45)]),
              N("Livestock", "\u0627\u0644\u0623\u0646\u0639\u0627\u0645",
                "Camels, cattle, sheep and goats are benefits for people; horses, "
                "mules and donkeys are for riding and adornment.",
                era=2, q=[(16, 5, 8), (6, 142, 144), (40, 79, 79)]),
              N("Birds", "\u0627\u0644\u0637\u064a\u0631",
                "Held aloft by Allah alone; among them the hoopoe of Sulayman and "
                "the Ababil.",
                era=2, q=[(67, 19, 19), (16, 79, 79), (27, 20, 28), (105, 3, 5)]),
              N("Insects and small creatures", "\u0627\u0644\u062d\u0634\u0631\u0627\u062a",
                "The ants, the bees, the spider, the locusts and the fly.",
                era=2, q=[(27, 18, 18), (16, 68, 68), (29, 41, 41), (7, 133, 133)],
                h=[H("bukhari", 3319,
                     "An ant bit one of the prophets, so he ordered the ants' "
                     "dwelling to be burnt; Allah then revealed to him: You have "
                     "destroyed a nation that glorifies Me.")]),
              N("Sea creatures", "\u062f\u0648\u0627\u0628 \u0627\u0644\u0628\u062d\u0631",
                "Fish, and the great whale that swallowed Yunus.",
                era=2, q=[(5, 96, 96), (37, 139, 148)]),
              N("Dogs", "\u0627\u0644\u0643\u0644\u0627\u0628",
                "Named in the Qur'an, and described by the Prophet \u0635\u0644\u0649 "
                "\u0627\u0644\u0644\u0647 \u0639\u0644\u064a\u0647 \u0648\u0633\u0644\u0645 as a species of creature.",
                era=2, q=[(18, 18, 18), (18, 22, 22)],
                h=[H("abudawud", 2845,
                     "Were dogs not a species of creature, I would have commanded "
                     "that they all be killed.")]),
              N("Snakes", "\u0627\u0644\u062d\u064a\u0627\u062a",
                "Some house snakes may be jinn; the Prophet \u0635\u0644\u0649 \u0627\u0644\u0644\u0647 "
                "\u0639\u0644\u064a\u0647 \u0648\u0633\u0644\u0645 commanded giving them notice before killing them.",
                era=2, q=[(7, 107, 107)]),
          ]),
        N("Created in Pairs", "\u0627\u0644\u0623\u0632\u0648\u0627\u062c",
          "Everything was created in pairs, so that people may reflect.",
          era=2, q=[(51, 49, 49), (36, 36, 36), (13, 3, 3)]),

        # ------------------------------------------------------------------ era 3
        N("The Angels", "\u0627\u0644\u0645\u0644\u0627\u0626\u0643\u0629",
          "Created from light. They never disobey Allah and do exactly as "
          "commanded. They are not female, and the Qur'an rejects that claim.",
          era=3, q=[(66, 6, 6), (21, 19, 20), (43, 19, 19), (53, 27, 27)],
          h=[H("muslim", 7495,
               "The angels were created from light, and the jinn from a smokeless "
               "flame of fire.")],
          children=[
              N("Winged angels", "\u0623\u0648\u0644\u0648 \u0627\u0644\u0623\u062c\u0646\u062d\u0629",
                "Some have two, three or four wings, or more; Jibril was seen with "
                "six hundred.",
                era=3, q=[(35, 1, 1)],
                h=[H("muslim", 432, "He saw Jibril and he had six hundred wings.")]),
              N("The great archangels", "\u0627\u0644\u0645\u0644\u0627\u0626\u0643\u0629 \u0627\u0644\u0645\u0642\u0631\u0628\u0648\u0646",
                "The three named in the Qur'an and the authentic supplications.",
                era=3, short="Archangels",
                children=[
                    N("Jibril", "\u062c\u0628\u0631\u064a\u0644",
                      "The Trustworthy Spirit, who brings revelation to the prophets.",
                      era=3, q=[(2, 97, 97), (26, 193, 193), (81, 19, 21)]),
                    N("Mika'il", "\u0645\u064a\u0643\u0627\u0626\u064a\u0644",
                      "Named in the Qur'an alongside Jibril; charged with provision "
                      "and rain by the understanding of the scholars.",
                      era=3, q=[(2, 98, 98)]),
                    N("Israfil", "\u0625\u0633\u0631\u0627\u0641\u064a\u0644",
                      "Will blow the Trumpet. Named in the Prophet's night supplication.",
                      era=3, q=[(39, 68, 68)],
                      h=[H("muslim", 770,
                           "O Allah, Lord of Jibril, Mika'il and Israfil, Creator of "
                           "the heavens and the earth.")]),
                ]),
              N("Bearers of the Throne", "\u062d\u0645\u0644\u0629 \u0627\u0644\u0639\u0631\u0634",
                "Eight on the Day of Judgment.",
                era=3, q=[(69, 17, 17), (40, 7, 7)], h=[H("abudawud", 4727)]),
              N("The Angel of Death", "\u0645\u0644\u0643 \u0627\u0644\u0645\u0648\u062a",
                "Takes the souls by Allah's command, with helpers.",
                era=3, q=[(32, 11, 11), (6, 61, 61)]),
              N("The Noble Recorders", "\u0627\u0644\u0643\u0631\u0627\u0645 \u0627\u0644\u0643\u0627\u062a\u0628\u0648\u0646",
                "Two for each person, seated on the right and on the left.",
                era=3, q=[(82, 10, 12), (50, 17, 18)]),
              N("Guardian angels", "\u0627\u0644\u0645\u0639\u0642\u0628\u0627\u062a",
                "They protect by Allah's command.",
                era=3, q=[(13, 11, 11), (6, 61, 61)]),
              N("Munkar and Nakir", "\u0645\u0646\u0643\u0631 \u0648\u0646\u0643\u064a\u0631",
                "The questioners in the grave. Their names come from a report graded "
                "hasan; the deceased hears the footsteps of those leaving.",
                era=3, q=[(23, 100, 100)],
                h=[H("tirmidhi", 1071,
                     "Two angels, black and blue-eyed, come to him. One is called "
                     "al-Munkar and the other al-Nakir."),
                   H("bukhari", 4699)]),
              N("Keepers of Hell", "\u062e\u0632\u0646\u0629 \u062c\u0647\u0646\u0645",
                "Their chief is Malik; nineteen guards; the Zabaniyah.",
                era=3, q=[(43, 77, 77), (74, 30, 31), (96, 18, 18)]),
              N("Keepers of Paradise", "\u062e\u0632\u0646\u0629 \u0627\u0644\u062c\u0646\u0629",
                "They greet the people of Paradise with peace.",
                era=3, short="Keepers of Jannah",
                q=[(39, 73, 73), (13, 23, 24)]),
              N("Angels of the mountains", "\u0645\u0644\u0627\u0626\u0643\u0629 \u0627\u0644\u062c\u0628\u0627\u0644",
                "One was sent to the Prophet \u0635\u0644\u0649 \u0627\u0644\u0644\u0647 \u0639\u0644\u064a\u0647 "
                "\u0648\u0633\u0644\u0645 after Ta'if and offered to crush the two "
                "mountains; he refused.",
                era=3, q=[(21, 107, 107)],
                h=[H("bukhari", 3231,
                     "The angel of the mountains called me and said: O Muhammad, "
                     "order what you wish.")]),
              N("Angels of remembrance", "\u0645\u0644\u0627\u0626\u0643\u0629 \u0627\u0644\u0630\u0643\u0631",
                "They travel the roads seeking gatherings of dhikr.",
                era=3, q=[(33, 41, 41)],
                h=[H("bukhari", 6408,
                     "Allah has angels who look for those who celebrate the praises "
                     "of Allah on the roads and paths.")]),
              N("Harut and Marut", "\u0647\u0627\u0631\u0648\u062a \u0648\u0645\u0627\u0631\u0648\u062a",
                "Mentioned in Babylon. Scholars differ on the details; only the "
                "Qur'an's statement is relied on.",
                era=3, q=[(2, 102, 102)]),
          ]),
        N("The Jinn", "\u0627\u0644\u062c\u0646",
          "Created from smokeless fire, before mankind. Free-willed, with believers "
          "and disbelievers among them as with humans.",
          era=3, q=[(15, 27, 27), (55, 15, 15), (51, 56, 56)],
          h=[H("muslim", 7495)],
          children=[
              N("Believing Jinn", "\u0627\u0644\u062c\u0646 \u0627\u0644\u0645\u0633\u0644\u0645\u0648\u0646",
                "Some listened to the Qur'an and returned to warn their people.",
                era=3, q=[(72, 1, 2), (72, 14, 14), (46, 29, 32)]),
              N("Unjust Jinn", "\u0627\u0644\u0642\u0627\u0633\u0637\u0648\u0646",
                "Those who turned aside from the straight way.",
                era=3, q=[(72, 14, 15)]),
              N("Devils of the Jinn", "\u0634\u064a\u0627\u0637\u064a\u0646 \u0627\u0644\u062c\u0646",
                "They whisper and inspire evil into the hearts of men and jinn.",
                era=3, q=[(6, 112, 112), (114, 4, 6)],
                children=[
                    N("Iblis", "\u0625\u0628\u0644\u064a\u0633",
                      "Was of the jinn, not an angel. He refused to prostrate to Adam "
                      "out of pride and was granted respite until the Day of Judgment.",
                      era=3, q=[(18, 50, 50), (2, 34, 34), (7, 12, 15), (15, 31, 35)],
                      children=[
                          N("Iblis's offspring and allies", "\u0630\u0631\u064a\u0629 \u0625\u0628\u0644\u064a\u0633 \u0648\u0623\u0639\u0648\u0627\u0646\u0647",
                            "He has offspring and hosts who take him as a patron.",
                            era=3, short="Iblis's offspring",
                            q=[(18, 50, 50), (7, 27, 27)]),
                      ]),
                    N("The 'Ifrit", "\u0627\u0644\u0639\u0641\u0631\u064a\u062a",
                      "A mighty jinn who offered to bring the throne of Saba'; "
                      "another tried to disrupt the Prophet's prayer.",
                      era=3, q=[(27, 39, 39)],
                      h=[H("bukhari", 461,
                           "A big demon from the jinn came to me last night and tried "
                           "to interrupt my prayer.")]),
                    N("The Qarin", "\u0627\u0644\u0642\u0631\u064a\u0646",
                      "A companion jinn assigned to every person, who urges him on.",
                      era=3, q=[(50, 23, 23)]),
                ]),
              N("Jinn in the service of Sulayman", "\u062c\u0646 \u0633\u0644\u064a\u0645\u0627\u0646",
                "Made to work for him by Allah's command: building, diving and carrying.",
                era=3, short="Jinn of Sulayman",
                q=[(34, 12, 13), (21, 82, 82)]),
              N("Three kinds of jinn", "\u0623\u0635\u0646\u0627\u0641 \u0627\u0644\u062c\u0646",
                "A report divides them into those that fly, those that are snakes and "
                "dogs, and those that settle and travel. Its attribution is discussed "
                "by the scholars, so no citation is offered for it here.",
                era=3),
              N("Food of the Jinn", "\u0637\u0639\u0627\u0645 \u0627\u0644\u062c\u0646",
                "Bones as their provision, and dung for their animals.",
                era=3, q=[(72, 9, 9)],
                h=[H("tirmidhi", 18,
                     "Do not cleanse yourselves with dung or bones, for indeed they "
                     "are the provision of your brothers among the jinn.")]),
          ]),

        # ------------------------------------------------------------------ era 4
        N("Adam", "\u0622\u062f\u0645",
          "Created directly from clay, the breath of the spirit blown into him, and "
          "the angels prostrated. His height was sixty cubits.",
          era=4, q=[(15, 26, 29), (32, 7, 9), (38, 71, 72)],
          h=[H("bukhari", 6227, "Allah created Adam, making him sixty cubits tall."),
             H("abudawud", 4693,
               "Allah created Adam from a handful which He took from the whole earth; "
               "so the children of Adam are in accordance with the earth: some red, "
               "some white, some black, and some in between.")],
          children=[
              N("Hawwa", "\u062d\u0648\u0627\u0621",
                "Created from Adam's soul. The report likens woman to a rib, an image "
                "of care and of gentle dealing, not of deficiency.",
                era=4, q=[(4, 1, 1), (7, 189, 189)],
                h=[H("bukhari", 3331,
                     "Treat women kindly, for a woman is created from a rib, and the "
                     "most curved portion of the rib is its upper portion.")]),
              N("The two sons of Adam", "\u0647\u0627\u0628\u064a\u0644 \u0648\u0642\u0627\u0628\u064a\u0644",
                "The first murder, and the first burial taught by a crow.",
                era=4, q=[(5, 27, 31)]),
              N("Prophets and Messengers", "\u0627\u0644\u0623\u0646\u0628\u064a\u0627\u0621 \u0648\u0627\u0644\u0631\u0633\u0644",
                "The Qur'an names twenty-five prophets and does not give their "
                "total number. Every nation was sent a warner, and some are named "
                "while others are not.",
                era=4, q=[(40, 78, 78), (16, 36, 36)],
                children=[
                    N("Idris", "\u0625\u062f\u0631\u064a\u0633",
                      "A prophet mentioned in the Qur'an, raised to a high station.",
                      era=4, q=[(19, 56, 57), (21, 85, 85)]),
                    N("Nuh", "\u0646\u0648\u062d",
                      "Preached to his people for a thousand years less fifty; the "
                      "flood came and his line continued through the survivors.",
                      era=4, q=[(71, 1, 28), (11, 25, 48), (37, 75, 77)],
                      children=[
                          N("The sons of Nuh", "\u0628\u0646\u0648 \u0646\u0648\u062d",
                            "The Qur'an says his descendants alone were made to remain. "
                            "A narration assigns three branches to Shem, Ham and "
                            "Japheth, but its grading is disputed and it is not relied "
                            "on here.",
                            era=4, q=[(37, 77, 77)],
                            h=[H("tirmidhi", 3231,
                                 "Sam was the father of the Arabs, Ham the father of the "
                                 "Ethiopians, and Yafith the father of the Romans.")]),
                      ]),
                ]),
          ]),

        # ------------------------------------------------------------------ era 5
        N("Peoples sent prophets", "\u0623\u0642\u0648\u0627\u0645 \u0623\u0631\u0633\u0644 \u0625\u0644\u064a\u0647\u0645",
          "Nations named in the Qur'an, each with its messenger and its end. The "
          "order follows the narrative sequence where it is clear; the relative "
          "timing of some peoples is not specified.",
          era=5, short="Peoples and prophets",
          children=[
              N("\u2018Ad and Hud", "\u0639\u0627\u062f",
                "A people of great stature who rejected their messenger; destroyed by "
                "a barren wind.",
                era=5, short="'Ad - Hud",
                q=[(7, 65, 72), (46, 21, 25), (69, 6, 8)]),
              N("Thamud and Salih", "\u062b\u0645\u0648\u062f",
                "Given the she-camel as a sign; they hamstrung it and were seized.",
                era=5, short="Thamud - Salih",
                q=[(7, 73, 79), (11, 61, 68)]),
              N("The people of Lut", "\u0642\u0648\u0645 \u0644\u0648\u0637",
                "Sent Lut, in the time of Ibrahim; they persisted in a thing no people "
                "before them had done, and the cities were overturned.",
                era=5, q=[(7, 80, 84), (11, 77, 83)]),
              N("Madyan and al-Ayka, Shu'ayb", "\u0645\u062f\u064a\u0646 \u0648\u0623\u0635\u062d\u0627\u0628 \u0627\u0644\u0623\u064a\u0643\u0629",
                "Warned against false measure; the Companions of the Thicket were "
                "named alongside them.",
                era=5, short="Madyan - Shu'ayb",
                q=[(7, 85, 93), (26, 176, 191)]),
              N("Saba', Sheba", "\u0633\u0628\u0623",
                "Given gardens and a sign; they turned aside and the flood of al-'Arim "
                "carried them away.",
                era=5, short="Saba'",
                q=[(34, 15, 19), (27, 22, 44)]),
              N("Ashab al-Rass, Qawm Tubba'", "\u0623\u0635\u062d\u0627\u0628 \u0627\u0644\u0631\u0633 \u0648\u0642\u0648\u0645 \u062a\u0628\u0639",
                "Peoples mentioned briefly among those destroyed; their place in time "
                "is not specified in the texts.",
                era=5, short="ar-Rass, Tubba'",
                q=[(25, 38, 38), (44, 37, 37)]),
              N("Ahl al-Kahf", "\u0623\u0647\u0644 \u0627\u0644\u0643\u0647\u0641",
                "The youths who slept in the cave; their number is left to Allah.",
                era=5, q=[(18, 9, 26)]),
              N("Dhul-Qarnayn", "\u0630\u0648 \u0627\u0644\u0642\u0631\u0646\u064a\u0646",
                "A righteous king given power on earth; he built the barrier.",
                era=5, q=[(18, 83, 98)]),
          ]),

        # ------------------------------------------------------------------ era 6
        N("Ibrahim", "\u0625\u0628\u0631\u0627\u0647\u064a\u0645",
          "The Friend of Allah. Both Isma'il and Ishaq descend from him, and through "
          "them the prophets of two lines.",
          era=6, q=[(2, 124, 135), (14, 35, 41), (37, 100, 113)],
          children=[
              N("Isma'il to the Arabs to Muhammad \u0635\u0644\u0649 \u0627\u0644\u0644\u0647 \u0639\u0644\u064a\u0647 \u0648\u0633\u0644\u0645",
                "\u0625\u0633\u0645\u0627\u0639\u064a\u0644 \u0625\u0644\u0649 \u0627\u0644\u0639\u0631\u0628 \u0625\u0644\u0649 \u0645\u062d\u0645\u062f",
                "From Isma'il came the Arabs, from them Quraysh, and from Quraysh "
                "Banu Hashim, and from Banu Hashim the Prophet \u0635\u0644\u0649 \u0627\u0644\u0644\u0647 "
                "\u0639\u0644\u064a\u0647 \u0648\u0633\u0644\u0645. The Qur'an records Ibrahim and "
                "Isma'il raising the House and asking for a messenger from among "
                "their descendants.",
                era=6, short="Isma'il to Muhammad",
                q=[(2, 127, 129), (14, 37, 37)]),
              N("Ishaq to Ya'qub to the Twelve Tribes",
                "\u0625\u0633\u062d\u0627\u0642 \u0625\u0644\u0649 \u064a\u0639\u0642\u0648\u0628 \u0625\u0644\u0649 \u0627\u0644\u0623\u0633\u0628\u0627\u0637",
                "Banu Isra'il; among their prophets were Yusuf, Musa, Harun, Dawud, "
                "Sulayman, Zakariyya, Yahya and 'Isa.",
                era=6, short="Ishaq to the Tribes",
                q=[(2, 136, 136), (7, 160, 160), (12, 6, 6), (19, 49, 58)],
                children=[
                    N("'Isa, son of Maryam", "\u0639\u064a\u0633\u0649 \u0627\u0628\u0646 \u0645\u0631\u064a\u0645",
                      "A prophet of Banu Isra'il, a descendant of Adam through Ibrahim "
                      "and Ishaq; created without a father, like Adam, by the command "
                      "Be.",
                      era=6, short="'Isa (no father)",
                      q=[(3, 59, 59), (19, 20, 21)]),
                ]),
          ]),

        # ------------------------------------------------------------------ era 7
        N("Bayt al-Ma'mur", "\u0627\u0644\u0628\u064a\u062a \u0627\u0644\u0645\u0639\u0645\u0648\u0631",
          "The frequented house above the seventh heaven; seventy thousand angels "
          "enter it each day and never return.",
          era=7, q=[(52, 4, 4)],
          h=[H("muslim", 416)]),
        N("Sidrat al-Muntaha", "\u0633\u062f\u0631\u0629 \u0627\u0644\u0645\u0646\u062a\u0647\u0649",
          "The lote tree at the utmost boundary, where the ascent of the Prophet "
          "\u0635\u0644\u0649 \u0627\u0644\u0644\u0647 \u0639\u0644\u064a\u0647 \u0648\u0633\u0644\u0645 reached its limit.",
          era=7, q=[(53, 14, 16)], h=[H("tirmidhi", 2541)]),
        N("Jannah, Paradise", "\u0627\u0644\u062c\u0646\u0629",
          "Already created and prepared for the God-fearing.",
          era=7, q=[(3, 133, 133), (55, 46, 46)], h=[H("bukhari", 22)],
          children=[
              N("Its people, and the Hur al-'Ayn", "\u0623\u0647\u0644\u0647\u0627 \u0648\u0627\u0644\u062d\u0648\u0631 \u0627\u0644\u0639\u064a\u0646",
                "Believers among mankind and jinn, and the pure companions prepared "
                "within.",
                era=7, short="Its people, Hur al-'Ayn",
                q=[(55, 72, 72), (56, 22, 23), (55, 56, 56)]),
          ]),
        N("Jahannam, Hellfire", "\u062c\u0647\u0646\u0645",
          "Already created and prepared for the disbelievers. Its fire is far hotter "
          "than worldly fire.",
          era=7, q=[(3, 131, 131), (74, 30, 30)],
          h=[H("tirmidhi", 2589,
               "Your ordinary fire is one of seventy parts of the Fire of Hell.")]),
        N("Barzakh", "\u0627\u0644\u0628\u0631\u0632\u062e",
          "The barrier between death and the resurrection.",
          era=7, q=[(23, 100, 100)]),
        N("Ya'juj and Ma'juj", "\u064a\u0623\u062c\u0648\u062c \u0648\u0645\u0623\u062c\u0648\u062c",
          "Nations from Adam's offspring, held behind the barrier until their "
          "release near the end of time.",
          era=7, q=[(18, 94, 99), (21, 96, 96)],
                          h=[H("bukhari", 6530,
               "Allah will say: O Adam, bring out the people of the Fire. He will "
               "say: How many? It will be said: Out of every thousand, nine hundred "
               "and ninety-nine.")]),
        N("The Beast of the Earth", "\u062f\u0627\u0628\u0629 \u0627\u0644\u0623\u0631\u0636",
          "One of the major signs of the Hour.",
          era=7, q=[(27, 82, 82)],
          h=[H("muslim", 7286)]),

        # ------------------------------------------------------------------ era 8
        N("The Trumpet Blast", "\u0627\u0644\u0646\u0641\u062e \u0641\u064a \u0627\u0644\u0635\u0648\u0631",
          "Israfil blows, and every living thing falls senseless; then he blows "
          "again and they stand looking on.",
          era=8, q=[(39, 68, 68)]),
        N("The Resurrection", "\u0627\u0644\u0628\u0639\u062b",
          "The dead are raised and brought before their Lord; man is informed that "
          "day of what he sent ahead and left behind.",
          era=8, q=[(75, 1, 15), (22, 7, 7)]),
        N("The Gathering", "\u0627\u0644\u062d\u0634\u0631",
          "The earth is spread plain and the people are gathered, none left out.",
          era=8, q=[(18, 47, 49)]),
        N("The Reckoning", "\u0627\u0644\u062d\u0633\u0627\u0628",
          "The scales are set with justice and no soul is wronged in the least.",
          era=8, q=[(21, 47, 47), (18, 49, 49)]),
        N("The Bridge", "\u0627\u0644\u0635\u0631\u0627\u0637",
          "Every soul passes over it; the Fire is shown to those who were warned.",
          era=8, q=[(19, 71, 72)]),
        N("The Record given", "\u0627\u0644\u0643\u062a\u0627\u0628",
          "Each person is handed a record of what he did, and reads it himself.",
          era=8, q=[(17, 13, 14), (18, 49, 49)]),
        N("The final abode", "\u0627\u0644\u062f\u0627\u0631 \u0627\u0644\u0622\u062e\u0631\u0629",
          "Paradise for the God-fearing and the Fire for those who denied, each "
          "entered after the reckoning.",
          era=8, q=[(3, 131, 136), (39, 73, 75)]),
    ],
)


if __name__ == "__main__":
    # Simple sanity walk so the data file can be checked on its own.
    def walk(node, depth=0, acc=None):
        acc = acc if acc is not None else [0]
        acc[0] += 1
        print("  " * depth + f"[{node['era']}] {node['en']}")
        for child in node["children"]:
            walk(child, depth + 1, acc)
        return acc[0]

    print("nodes:", walk(TREE))
