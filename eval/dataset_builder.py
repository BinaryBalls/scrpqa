"""
eval/dataset_builder.py
------------------------
Builds the 75-query evaluation dataset used in ablation experiments.

Queries span all 18 chapters, covering philosophical themes:
  - Karma Yoga (duty, action, detachment)
  - Jnana Yoga (knowledge, self, Brahman)
  - Bhakti Yoga (devotion, surrender)
  - Raja Yoga (meditation, mind control)
  - Dharma, moksha, maya, gunas, etc.

Output: data/dataset_75qa.json
Run:    python eval/dataset_builder.py
"""

import json
from pathlib import Path

OUTPUT_PATH = Path("data/dataset_75qa.json")

# 75 curated Q&A pairs with ground truth answers and relevant verse references
# Ground truth answers are grounded in canonical Gita translations
EVAL_DATASET = [
    # KARMA YOGA
    {"id": "Q001", "question": "What does the Gita say about performing duty without attachment to results?", "ground_truth": "The Gita teaches to perform one's duty (svadharma) without attachment to the fruits of action. This is the essence of Karma Yoga. Krishna instructs Arjuna to act without desire for reward, surrendering the outcome to the Divine.", "relevant_chapters": [2, 3, 5]},
    {"id": "Q002", "question": "What is the concept of nishkama karma in the Bhagavad Gita?", "ground_truth": "Nishkama karma refers to desireless action — performing one's duties without craving or aversion toward results. Krishna emphasizes this in Chapter 2 as the path to inner freedom.", "relevant_chapters": [2, 3]},
    {"id": "Q003", "question": "What does Krishna say about those who are attached to the fruits of their actions?", "ground_truth": "Krishna says that those attached to the fruits of action are bound by karma and undergo repeated birth. He urges Arjuna to renounce attachment and act with equanimity.", "relevant_chapters": [2, 5]},
    {"id": "Q004", "question": "How does the Gita define inaction versus renunciation of action?", "ground_truth": "The Gita distinguishes between mere inaction (not acting at all) and true renunciation (acting without ego or desire for results). True sannyasa is inner renunciation, not physical withdrawal.", "relevant_chapters": [3, 5, 18]},
    {"id": "Q005", "question": "What is svadharma and why does Krishna urge Arjuna to follow it?", "ground_truth": "Svadharma is one's own duty according to one's nature and station in life. Krishna says it is better to perform one's own duty imperfectly than another's duty perfectly, because following one's svadharma leads to spiritual growth.", "relevant_chapters": [3, 18]},

    # JNANA YOGA
    {"id": "Q006", "question": "What does the Gita say about the immortality of the soul?", "ground_truth": "The Gita teaches that the soul (Atman) is eternal, unborn, undying, and indestructible. The body perishes but the soul is never born nor does it die. This is stated clearly in Chapter 2.", "relevant_chapters": [2]},
    {"id": "Q007", "question": "How does the Gita describe the relationship between the Atman and Brahman?", "ground_truth": "The Gita describes the individual soul (Atman) as a fragment of the Supreme (Brahman/Paramatman). Through knowledge and devotion, the individual realizes its essential identity with Brahman.", "relevant_chapters": [7, 13, 15]},
    {"id": "Q008", "question": "What is the nature of true knowledge according to the Bhagavad Gita?", "ground_truth": "True knowledge (jnana) according to the Gita is the direct realization of the self as distinct from the body and mind, and ultimately as one with Brahman. Ignorance (avidya) is the root cause of suffering.", "relevant_chapters": [13, 14]},
    {"id": "Q009", "question": "What does the Gita say about the field and the knower of the field?", "ground_truth": "In Chapter 13, Krishna explains kshetra (the field — the body and material nature) and kshetrajna (the knower of the field — the soul and ultimately the Supreme). Understanding this distinction is true knowledge.", "relevant_chapters": [13]},
    {"id": "Q010", "question": "How does the Gita describe maya?", "ground_truth": "Maya is described as the divine illusion (Krishna's power) that causes beings to mistake the temporary material world for ultimate reality. Krishna says his maya is difficult to transcend, but those who take refuge in him cross over it.", "relevant_chapters": [7]},

    # BHAKTI YOGA
    {"id": "Q011", "question": "What does Krishna say about devotion in the Bhagavad Gita?", "ground_truth": "Krishna declares in Chapter 12 that devotion (bhakti) is the highest path. Those who worship him with constant devotion, full of faith, are considered the best yogis. Surrender and love for the Divine are central.", "relevant_chapters": [9, 12]},
    {"id": "Q012", "question": "What is the significance of surrendering to God in the Gita?", "ground_truth": "Krishna asks Arjuna to surrender all actions, duties, and the self to him (sharanagati). In Chapter 18, he promises that those who surrender to him will cross all sins and attain liberation.", "relevant_chapters": [18]},
    {"id": "Q013", "question": "How does the Gita describe the four types of devotees?", "ground_truth": "In Chapter 7, Krishna describes four types of devotees who approach him: the distressed, the seeker of knowledge, the seeker of wealth, and the wise. The wise, who know the Divine in truth, are the highest.", "relevant_chapters": [7]},
    {"id": "Q014", "question": "What does Krishna say about those who worship other deities?", "ground_truth": "Krishna says that even those who worship other gods with devotion ultimately worship him, though by a wrong method. The fruits given by other deities are temporary, while devotion to him leads to liberation.", "relevant_chapters": [9]},
    {"id": "Q015", "question": "What does the Gita say about equanimity toward all beings?", "ground_truth": "The Gita teaches that a true devotee and yogi sees the same Atman in all beings and maintains equal vision (samadrishti) toward all. This equality of vision is a mark of the realized soul.", "relevant_chapters": [6, 12, 13]},

    # RAJA YOGA / MEDITATION
    {"id": "Q016", "question": "How does the Gita describe the practice of meditation?", "ground_truth": "Chapter 6 details meditation practice — the yogi should sit in a clean, firm seat, hold the body erect, control the senses, and focus the mind on the self. The goal is to calm the mind and attain inner stillness.", "relevant_chapters": [6]},
    {"id": "Q017", "question": "What does Krishna say about controlling the mind?", "ground_truth": "Krishna acknowledges the difficulty of controlling the restless mind but says it can be done through practice (abhyasa) and dispassion (vairagya). A mind under control becomes one's greatest friend.", "relevant_chapters": [6]},
    {"id": "Q018", "question": "What happens to a person who fails in yoga?", "ground_truth": "Krishna reassures that one who has strived in yoga but not attained perfection takes birth in a pure, prosperous family or a family of wise yogis, and then continues the spiritual effort from where they left off.", "relevant_chapters": [6]},
    {"id": "Q019", "question": "What is the state of the steady-minded sage (sthitaprajna) in the Gita?", "ground_truth": "The sthitaprajna is one of steady wisdom, unmoved by sorrow, free from craving for pleasure, devoid of fear and anger, unattached. Such a sage is stable in all circumstances and sees the self clearly.", "relevant_chapters": [2]},
    {"id": "Q020", "question": "What does the Gita say about sleep, eating, and lifestyle for a yogi?", "ground_truth": "The Gita prescribes moderation — yoga is not for one who eats or sleeps too much or too little. A yogi who is moderate in food, recreation, effort, sleep, and wakefulness attains the yoga that destroys all suffering.", "relevant_chapters": [6]},

    # THREE GUNAS
    {"id": "Q021", "question": "What are the three gunas and how do they influence human nature?", "ground_truth": "The three gunas — sattva (purity), rajas (passion), tamas (inertia) — are the fundamental qualities of nature (prakriti). All beings and actions are governed by their combination. Transcending the gunas leads to liberation.", "relevant_chapters": [14, 17, 18]},
    {"id": "Q022", "question": "How does the Gita classify knowledge according to the three gunas?", "ground_truth": "Sattvic knowledge sees the one imperishable reality in all beings. Rajasic knowledge sees distinct separate realities. Tamasic knowledge clings to one thing as the whole, without reason. Chapter 18 details this.", "relevant_chapters": [18]},
    {"id": "Q023", "question": "How does the Gita classify food according to the three gunas?", "ground_truth": "Sattvic foods are pure, wholesome, and promote health and cheerfulness. Rajasic foods are bitter, sour, salty, and cause pain. Tamasic foods are stale, tasteless, impure, and promote inertia. This is described in Chapter 17.", "relevant_chapters": [17]},
    {"id": "Q024", "question": "What is the nature of a person who has transcended the three gunas?", "ground_truth": "A gunatita (one beyond the gunas) is equal in pleasure and pain, equal toward gold and stone, unmoved by praise or blame, does not distinguish between friend and enemy, and has renounced all undertakings. Chapter 14 describes such a sage.", "relevant_chapters": [14]},
    {"id": "Q025", "question": "What does the Gita say about the three types of faith?", "ground_truth": "Faith is of three kinds according to one's nature. Sattvic persons worship gods, rajasic persons worship power and wealth, tamasic persons worship spirits and ghosts. Chapter 17 explains how faith shapes one's conduct and worship.", "relevant_chapters": [17]},

    # DHARMA & MOKSHA
    {"id": "Q026", "question": "What does the Gita say about moksha or liberation?", "ground_truth": "Moksha is the liberation from the cycle of birth and death (samsara). The Gita teaches that it is attained through knowledge, devotion, and desireless action. The liberated soul merges into Brahman or dwells eternally in the Divine presence.", "relevant_chapters": [5, 8, 14, 18]},
    {"id": "Q027", "question": "What is the Gita's teaching on rebirth and the cycle of samsara?", "ground_truth": "The Gita describes the soul as passing through bodies like one changes garments. After death, the soul takes a new birth according to its accumulated karma. Liberation ends this cycle.", "relevant_chapters": [2, 8]},
    {"id": "Q028", "question": "What does the Gita say about the two paths — the bright and the dark — after death?", "ground_truth": "In Chapter 8, Krishna describes two paths after death: the bright path (devayana) leads to no return, while the dark path (pitriyana) leads to eventual rebirth. The enlightened yogi attains the supreme abode and does not return.", "relevant_chapters": [8]},
    {"id": "Q029", "question": "How does the Gita describe the supreme abode of Krishna?", "ground_truth": "Krishna describes his supreme abode as the eternal realm beyond the sun, moon, and fire — the highest heaven from which there is no return. Those who attain it are liberated from samsara.", "relevant_chapters": [8, 15]},
    {"id": "Q030", "question": "What is the Gita's teaching on sin and its consequences?", "ground_truth": "The Gita acknowledges that wrong action creates karma and binds the soul. However, true knowledge burns all karma as fire burns fuel. Surrender to Krishna also liberates one from all sin.", "relevant_chapters": [4, 18]},

    # DIVINE MANIFESTATION
    {"id": "Q031", "question": "How does the Gita describe the divine manifestations (vibhutis) of Krishna?", "ground_truth": "In Chapter 10, Krishna describes his divine glories: he is the Atman in all beings, Vishnu among the Adityas, the sun among the luminaries, Meru among mountains, the ocean among waters, and Rama among warriors.", "relevant_chapters": [10]},
    {"id": "Q032", "question": "What does Krishna reveal in the Vishvarupa (cosmic form) in Chapter 11?", "ground_truth": "Krishna reveals his universal form (Vishvarupa) to Arjuna — an infinite, blazing, many-faced form containing all of creation, all gods, all beings. Arjuna is overwhelmed and asks Krishna to return to his gentle human form.", "relevant_chapters": [11]},
    {"id": "Q033", "question": "What does the Gita say about divine birth — why Krishna takes human form?", "ground_truth": "Krishna explains that whenever righteousness declines and unrighteousness rises, he takes birth to protect the good, destroy evil, and re-establish dharma. This is described in Chapter 4.", "relevant_chapters": [4]},
    {"id": "Q034", "question": "What does the Gita say about the sacred fig tree (Ashvattha)?", "ground_truth": "In Chapter 15, Krishna describes the imperishable Ashvattha tree rooted above and branching below — a symbol of samsara (the world of experience). The wise cut it with the sword of non-attachment and seek the supreme state.", "relevant_chapters": [15]},
    {"id": "Q035", "question": "What is the relationship between Krishna and the universe according to the Gita?", "ground_truth": "Krishna states that all of existence is pervaded by him, yet he transcends it. All beings are in him, yet he is not limited by them. He is both the material cause and the sustainer of the universe.", "relevant_chapters": [9, 10]},

    # SELF & EGO
    {"id": "Q036", "question": "What does the Gita say about the ego and its role in suffering?", "ground_truth": "The Gita teaches that the false identification with the ego (ahamkara) — believing oneself to be the doer of actions — is the root of bondage. The wise see the self as the witness, not the agent.", "relevant_chapters": [3, 13, 18]},
    {"id": "Q037", "question": "How does the Gita distinguish between the body and the self?", "ground_truth": "The Gita firmly distinguishes the eternal self (Atman) from the impermanent body and mind. The self is unborn, undying, and cannot be cut, burned, or dried. The body is mortal and changes, but the self remains constant.", "relevant_chapters": [2]},
    {"id": "Q038", "question": "What does the Gita say about the pure self beyond the senses?", "ground_truth": "The Gita describes the hierarchy: senses are superior to the body, the mind is superior to the senses, the intellect to the mind, and the Atman is beyond the intellect. Knowing this, one can control the senses and conquer desire.", "relevant_chapters": [3]},
    {"id": "Q039", "question": "What is the Gita's teaching on desire and anger as enemies?", "ground_truth": "Krishna identifies desire (kama) and anger (krodha) — born of rajas — as the great enemies of the spiritual seeker. They cloud wisdom and delude the soul. Overcoming them is essential for liberation.", "relevant_chapters": [3]},
    {"id": "Q040", "question": "What are the divine and demonic qualities described in the Gita?", "ground_truth": "Chapter 16 describes divine qualities (fearlessness, purity, compassion, non-violence, truth) and demonic qualities (arrogance, cruelty, delusion, pride). Divine qualities lead to liberation; demonic qualities lead to bondage.", "relevant_chapters": [16]},

    # SACRIFICE & WORSHIP
    {"id": "Q041", "question": "What does the Gita say about sacrifice (yajna)?", "ground_truth": "The Gita describes sacrifice broadly — not just ritual offerings but any selfless action offered to the Divine. In Chapter 3, Krishna says the world is sustained by sacrifice. In Chapter 4, he describes knowledge as the highest sacrifice.", "relevant_chapters": [3, 4, 17]},
    {"id": "Q042", "question": "What is the significance of offering actions to Krishna in the Gita?", "ground_truth": "Krishna invites Arjuna to offer all actions — eating, giving, tapas, and every deed — to him as a devotional act. This transforms ordinary action into worship and purifies the soul.", "relevant_chapters": [9, 18]},
    {"id": "Q043", "question": "What does the Gita say about the sacred syllable Om?", "ground_truth": "The Gita describes Om as the syllable of Brahman. Krishna says in Chapter 8 that the one who departs the body chanting Om with the mind fixed on the Divine attains the supreme state.", "relevant_chapters": [8, 17]},
    {"id": "Q044", "question": "How does the Gita describe austerity (tapas)?", "ground_truth": "The Gita describes three forms of tapas — of body (worship, cleanliness, continence), of speech (truthful, kind, scriptural speech), and of mind (serenity, self-restraint). Sattvic tapas is performed without attachment to results.", "relevant_chapters": [17]},
    {"id": "Q045", "question": "What does the Gita say about charity (dana)?", "ground_truth": "The Gita approves of giving as a duty — sattvic giving is done at the right time and place to a worthy person without expectation of return. Rajasic giving expects reward; tamasic giving is done with contempt and at the wrong time and place.", "relevant_chapters": [17]},

    # ARJUNA'S DILEMMA
    {"id": "Q046", "question": "Why does Arjuna refuse to fight at the start of the Gita?", "ground_truth": "Arjuna sees his kinsmen, teachers, and friends arrayed against him in battle and is overcome with grief, compassion, and confusion about his duty. He fears the sin of killing his family and wonders whether victory is even worth it.", "relevant_chapters": [1, 2]},
    {"id": "Q047", "question": "How does Krishna respond to Arjuna's grief in the second chapter?", "ground_truth": "Krishna initially rebukes Arjuna for his faint-heartedness, calling it unworthy of an Aryan. He then explains the immortality of the soul, the nature of duty, and the wisdom of desireless action — the foundational philosophy of the Gita.", "relevant_chapters": [2]},
    {"id": "Q048", "question": "What does Krishna say about the duty of a warrior in the Gita?", "ground_truth": "Krishna tells Arjuna that as a kshatriya, battle is his duty. There is nothing higher for a warrior than a righteous war. To refuse would mean dishonor and sin. He must fight, leaving outcomes to the Divine.", "relevant_chapters": [2, 3, 18]},
    {"id": "Q049", "question": "What is Krishna's final instruction to Arjuna at the end of the Gita?", "ground_truth": "At the end of Chapter 18, Krishna summarizes his teaching: abandon all duties, take refuge in him alone, and he will liberate Arjuna from all sin. He asks Arjuna to reflect on this and act as he chooses.", "relevant_chapters": [18]},
    {"id": "Q050", "question": "What does Arjuna say after hearing the Gita?", "ground_truth": "Arjuna says his delusion has been destroyed by Krishna's grace, his memory is restored, his doubts are resolved, and he will do as Krishna commands. He declares himself ready to fight.", "relevant_chapters": [18]},

    # KARMA & ACTION
    {"id": "Q051", "question": "What are the five causes of action described in the Gita?", "ground_truth": "Chapter 18 lists five factors that accomplish every action: the body (seat of action), the agent (doer), the various instruments (senses), the many kinds of efforts, and the Divine (Daiva) as the fifth cause. The unwise see only the self as the doer.", "relevant_chapters": [18]},
    {"id": "Q052", "question": "What does the Gita say about the fourfold division of society (varna)?", "ground_truth": "Krishna states that the fourfold division (Brahmin, Kshatriya, Vaishya, Shudra) was created by him according to the distribution of qualities (gunas) and duties (karma). This is described in Chapter 4.", "relevant_chapters": [4, 18]},
    {"id": "Q053", "question": "What does the Gita say about the cycle of creation and destruction?", "ground_truth": "The Gita describes the cosmic cycle: all beings emerge at the start of a day of Brahma and are absorbed at nightfall, only to re-emerge in the next cycle. Beyond this cycle lies the unmanifest eternal state.", "relevant_chapters": [8, 9]},
    {"id": "Q054", "question": "What is the Gita's teaching on the impermanence of the world?", "ground_truth": "Krishna calls the world a place of impermanence and suffering (duhkhalayam ashashvatam). He urges Arjuna not to grieve over what is temporary but to seek the eternal through devotion and knowledge.", "relevant_chapters": [8, 9, 15]},
    {"id": "Q055", "question": "How does the Gita describe the Supreme Purusha (Purushottama)?", "ground_truth": "In Chapter 15, Krishna describes three: the perishable (all beings), the imperishable (the unchanging soul), and the supreme Purushottama who pervades and sustains all. He transcends both the perishable and the imperishable.", "relevant_chapters": [15]},

    # MISCELLANEOUS THEMES
    {"id": "Q056", "question": "What does the Gita say about the guru-disciple relationship?", "ground_truth": "The Gita illustrates the guru-disciple relationship through Krishna and Arjuna. In Chapter 4, Krishna says to approach a wise teacher, question them, and serve them to receive knowledge that cuts through delusion.", "relevant_chapters": [4]},
    {"id": "Q057", "question": "What is the Gita's view on non-violence (ahimsa)?", "ground_truth": "Ahimsa is listed among the divine qualities in Chapter 16 and is part of the austerity of body in Chapter 17. However, the Gita contextualizes non-violence within one's duty — Arjuna's duty as a warrior requires fighting in a righteous war.", "relevant_chapters": [16, 17]},
    {"id": "Q058", "question": "What does the Gita say about friendship with Krishna?", "ground_truth": "Krishna describes himself as the friend dwelling in the hearts of all beings. In Chapter 9, he calls himself the equal-minded friend who gives and sustains. The highest form of this relationship is the devotee-Lord friendship.", "relevant_chapters": [9, 11]},
    {"id": "Q059", "question": "What does the Gita say about fear?", "ground_truth": "Fearlessness (abhaya) is the first divine quality listed in Chapter 16. Krishna assures Arjuna throughout the Gita that the soul cannot be harmed and that one who truly knows the self has nothing to fear.", "relevant_chapters": [2, 16]},
    {"id": "Q060", "question": "What is the Gita's teaching on equanimity in success and failure?", "ground_truth": "The Gita repeatedly instructs to remain equal-minded in success and failure, pleasure and pain, gain and loss. This equipoise (samatvam) is yoga itself, and the hallmark of the wise.", "relevant_chapters": [2, 6, 12]},

    # CHAPTERS 13-18 SPECIFIC
    {"id": "Q061", "question": "What are the twenty qualities of wisdom described in Chapter 13?", "ground_truth": "Chapter 13 lists qualities of true knowledge including humility, non-violence, patience, uprightness, service to the teacher, purity, steadfastness, self-control, dispassion for sense objects, absence of ego, and reflection on the pain of birth and death.", "relevant_chapters": [13]},
    {"id": "Q062", "question": "What does the Gita say about the three types of renunciation in Chapter 18?", "ground_truth": "Chapter 18 describes three types of renunciation: tamasic (abandoning duty out of delusion), rajasic (abandoning duty out of fear of bodily trouble), and sattvic (performing duty while renouncing attachment and fruits). Sattvic renunciation is the highest.", "relevant_chapters": [18]},
    {"id": "Q063", "question": "What does the Gita say about the nature of the intellect in Chapter 18?", "ground_truth": "Chapter 18 classifies the intellect: sattvic intellect knows the path of action and renunciation, right and wrong, fear and fearlessness; rajasic intellect confuses dharma and adharma; tamasic intellect sees everything in the wrong light.", "relevant_chapters": [18]},
    {"id": "Q064", "question": "What is the Gita's teaching on the three types of happiness?", "ground_truth": "Chapter 18 describes: sattvic happiness — bitter at first like poison but sweet as nectar; rajasic happiness — sweet at first but bitter in the end; tamasic happiness — self-delusion arising from sleep, sloth, and carelessness.", "relevant_chapters": [18]},
    {"id": "Q065", "question": "What does the Gita say about hearing and sharing the Gita itself?", "ground_truth": "Krishna says in Chapter 18 that one who studies the Gita worships him through the sacrifice of knowledge. One who hears it with faith and without criticism attains the blessed worlds of the righteous.", "relevant_chapters": [18]},

    # CHAPTER-SPECIFIC QUERIES
    {"id": "Q066", "question": "What is the yoga of knowledge described in Chapter 4?", "ground_truth": "Chapter 4 describes jnana yoga — the yoga of knowledge. Krishna says divine knowledge is the most purifying. Even a sinner crosses all evil by the boat of knowledge. He instructs Arjuna to cut doubt with the sword of knowledge.", "relevant_chapters": [4]},
    {"id": "Q067", "question": "What does Chapter 7 say about those who do not know Krishna?", "ground_truth": "Krishna says the deluded, not knowing his higher nature beyond matter, do not seek him. Their knowledge is taken away by the power of maya. Only the rare soul, after many births, reaches the wisdom that 'Vasudeva is all'.", "relevant_chapters": [7]},
    {"id": "Q068", "question": "What does Chapter 9 say about the most secret teaching?", "ground_truth": "Chapter 9 opens with Krishna declaring he will reveal the most secret and royal knowledge — raja vidya, raja guhyam — knowledge of the self and of devotion, which is pure, direct, easy to practice, and imperishable.", "relevant_chapters": [9]},
    {"id": "Q069", "question": "What does the Gita say about taking refuge in Krishna alone?", "ground_truth": "In Chapter 18, Krishna's final instruction is the most important: abandon all dharmas and take refuge in him alone. He alone will liberate from all sins. This sharanagati (surrender) is the summit of the Gita's teaching.", "relevant_chapters": [18]},
    {"id": "Q070", "question": "What does Krishna say about those who are dear to him in Chapter 12?", "ground_truth": "Chapter 12 describes the qualities of the devotee dear to Krishna: free from hatred, friendly to all, free from ego and possessiveness, equal in pain and pleasure, forgiving, contented, steady, with mind and intellect fixed on Krishna.", "relevant_chapters": [12]},

    # APPLIED / CONTEMPORARY
    {"id": "Q071", "question": "How can the Gita's teachings on karma be applied to modern work life?", "ground_truth": "The Gita teaches working with full effort while detaching from outcomes — relevant to performance anxiety, burnout, and ethical decision-making at work. Svadharma maps to one's authentic vocation; nishkama karma to purpose-driven work.", "relevant_chapters": [2, 3, 5]},
    {"id": "Q072", "question": "What does the Gita teach about dealing with grief and loss?", "ground_truth": "The Gita's opening message addresses grief directly. Krishna teaches that grief over the inevitable is unworthy of the wise. Understanding the immortality of the soul and the impermanence of all things is the cure for excessive sorrow.", "relevant_chapters": [2]},
    {"id": "Q073", "question": "What is the Gita's guidance on ethical leadership and decision-making?", "ground_truth": "The Gita teaches leaders to act for the welfare of all beings (lokasamgraha), not for personal gain. A wise leader sets the standard — what the great ones do, others follow. This is discussed in Chapter 3.", "relevant_chapters": [3]},
    {"id": "Q074", "question": "How does the Gita address conflict between duty and compassion?", "ground_truth": "Arjuna's dilemma represents this conflict. Krishna's resolution is not to suppress compassion but to elevate understanding — seeing the eternal soul beyond the temporary body resolves the apparent conflict between compassion and duty.", "relevant_chapters": [1, 2, 3]},
    {"id": "Q075", "question": "What is the ultimate message of the Bhagavad Gita?", "ground_truth": "The ultimate message is to perform one's duty selflessly, cultivate devotion and knowledge, realize the eternal self, and surrender fully to the Divine. This path — whatever form it takes — leads to liberation from the cycle of birth and death.", "relevant_chapters": [18]},
]


def build_dataset():
    """Write the 75-query eval dataset to JSON."""
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        json.dump(EVAL_DATASET, f, ensure_ascii=False, indent=2)
    print(f"Saved {len(EVAL_DATASET)} Q&A pairs to {OUTPUT_PATH}")


def load_dataset() -> list[dict]:
    """Load the eval dataset from JSON."""
    if not OUTPUT_PATH.exists():
        build_dataset()
    with open(OUTPUT_PATH, encoding="utf-8") as f:
        return json.load(f)


if __name__ == "__main__":
    build_dataset()
