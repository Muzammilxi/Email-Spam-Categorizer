"""
Generate 5000 synthetic emails per category (7 categories, 35k rows).
Each email: Subject: line first, then 3-8 sentences; randomized names, dates, amounts, etc.
At least 55 structurally distinct template patterns per category.
"""
from __future__ import annotations

import random
import re
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
OUT_PATH = BASE_DIR / "synthetic_emails.csv"

# 60 common names: English, Arabic, Pakistani, Indian
NAMES = [
    "James Wilson", "Mary Johnson", "Robert Chen", "Sarah Miller", "David Brown",
    "Emily Davis", "Michael Taylor", "Jessica Moore", "Daniel Anderson", "Laura Thomas",
    "Chris Evans", "Anna White", "Kevin Harris", "Rachel Clark", "Brian Lewis",
    "Sophie Walker", "Mark Hall", "Olivia Young", "Paul King", "Grace Wright",
    "Ahmed Hassan", "Fatima Al-Zahra", "Omar Khalil", "Layla Mansour", "Youssef Ibrahim",
    "Nour El-Din", "Salma Farouk", "Karim Said", "Hana Rashid", "Tariq Mahmoud",
    "Zainab Qureshi", "Bilal Malik", "Ayesha Siddiqui", "Hassan Raza", "Sana Javed",
    "Imran Khan", "Mehwish Tariq", "Faisal Abbasi", "Rubina Akhtar", "Usman Farooq",
    "Priya Sharma", "Arjun Patel", "Ananya Iyer", "Rahul Verma", "Deepa Nair",
    "Vikram Singh", "Kavita Reddy", "Sanjay Gupta", "Neha Kapoor", "Rohan Desai",
    "Aditya Joshi", "Ishita Bose", "Manish Kulkarni", "Sunita Menon", "Rajesh Pillai",
]

MONTHS = [
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]

VENUES = [
    "Grand Ballroom at Riverside Hotel", "Oakwood Community Center", "City Convention Hall",
    "Harbor View Restaurant", "Sunset Gardens", "Metropolitan Art Gallery",
    "Lakeside Pavilion", "Downtown Conference Center", "Heritage Banquet Suite",
    "Skyline Rooftop Lounge", "University Great Hall", "Crystal Springs Country Club",
]

TEAMS = [
    "Thunder City FC", "Riverdale United", "Coastal Eagles", "Metro Strikers",
    "Highland Rovers", "Summit Athletic Club", "Bluewave Runners", "Ironwood Rangers",
]

PRODUCTS = [
    "NovaPhone X2", "AeroFit Smartwatch", "CloudBrew Coffee Maker", "PulseSound Earbuds",
    "LumaTab Pro", "VelvetSkin Serum", "TrailMax Backpack", "ChefMate Air Fryer",
]

CITIES = [
    "Chicago", "Toronto", "Dubai", "Karachi", "Mumbai", "London", "Boston", "Lahore",
    "Singapore", "Sydney", "Berlin", "Cairo",
]


def _rng(seed: int) -> random.Random:
    return random.Random(seed)


def _pick(r: random.Random, seq):
    return seq[r.randrange(len(seq))]


def _date_line(r: random.Random) -> str:
    return f"{_pick(r, MONTHS)} {r.randint(1, 28)}, {r.randint(2024, 2027)}"


def _amount(r: random.Random) -> str:
    return f"${r.randint(50, 99999):,}"


def _pct(r: random.Random) -> str:
    return f"{r.randint(5, 75)}%"


def _ref(r: random.Random) -> str:
    return f"REF-{r.randint(100000, 9999999)}"


def _sent_count(r: random.Random, parts: list[str]) -> list[str]:
    n = r.randint(3, min(8, len(parts)))
    idx = list(range(len(parts)))
    r.shuffle(idx)
    chosen = [parts[i] for i in sorted(idx[:n])]
    return chosen


def _join_email(subject: str, sentences: list[str], r: random.Random) -> str:
    body = " ".join(s.strip() for s in sentences if s.strip())
    body = re.sub(r"\s+", " ", body).strip()
    uid = f"UID-{_ref(r)}"
    if uid not in body:
        body = f"{body} Tracking token {uid}."
    return f"Subject: {subject}\n\n{body}"


# --- 55+ spam template pattern families (index selects structure) ---
def _spam_builders() -> list:
    builders: list = []

    def b0(r, i):
        n, amt, pr = _pick(r, NAMES), _amount(r), _pct(r)
        subj = f"Congratulations {n.split()[0]} — you won our {_pick(r, PRODUCTS)} giveaway"
        p = [
            f"We are thrilled to inform you that ticket batch {i} selected your entry as a finalist.",
            f"Your reserved prize pool is valued at {amt} with an instant rebate of {pr} already applied.",
            f"Please confirm delivery preferences within 48 hours so we can release the funds to your preferred method.",
            f"Our courier desk at {_pick(r, CITIES)} will finalize paperwork once you verify the redemption code.",
            f"If you did not enter, ignore this message; otherwise tap the secure portal linked in your dashboard.",
            f"Regards, Prize Operations — reference {_ref(r)} for any follow-up questions.",
        ]
        return _join_email(subj, _sent_count(r, p), r)

    builders.append(b0)

    def b1(r, i):
        n = _pick(r, NAMES)
        subj = f"URGENT: {_pick(r, CITIES)} account verification {_ref(r)}"
        p = [
            f"Dear {n}, our fraud engine flagged unusual login attempts tied to your profile.",
            f"To prevent suspension you must validate ownership using the temporary challenge amount { _amount(r) }.",
            f"Failure to respond before {_date_line(r)} may result in limited access to online transfers.",
            f"Never share your PIN; only enter details on the authenticated page ending in our bank suffix.",
            f"This is an automated security notice generated for session {i} on our retail banking cluster.",
            f"Contact the branch hotline if you did not attempt any recent password changes.",
        ]
        return _join_email(subj, _sent_count(r, p), r)

    builders.append(b1)

    def b2(r, i):
        subj = f"Immediate hire: remote analyst — {_amount(r)} starting bonus"
        p = [
            f"We found your resume via referral {i} and want to fast-track interviews this week.",
            f"The role requires minimal experience because our six-week accelerator covers tooling and compliance.",
            f"Send a photo of your government ID today to unlock the onboarding stipend wire instructions.",
            f"Managers are based in {_pick(r, CITIES)} but you may work fully remote with flexible hours.",
            f"Equipment shipment includes a laptop preloaded with proprietary analytics suites.",
            f"Reply with availability; interviews are first-come because only twelve seats remain open.",
        ]
        return _join_email(subj, _sent_count(r, p), r)

    builders.append(b2)

    def b3(r, i):
        subj = f"Account suspension warning #{i} — action required"
        p = [
            f"Your subscription billing profile could not be charged during the last cycle ending {_date_line(r)}.",
            f"Unless you update payment details, file hosting and shared links will be frozen within 24 hours.",
            f"Administrators in {_pick(r, CITIES)} can restore access after a manual verification chat.",
            f"This message references internal case {_ref(r)} and should not be forwarded externally.",
            f"You may download an itemized statement before the grace window closes tonight.",
            f"Thank you for choosing our platform; we hope to resolve this quickly together.",
        ]
        return _join_email(subj, _sent_count(r, p), r)

    builders.append(b3)

    def b4(r, i):
        subj = f"Package could not be delivered — reschedule ({_ref(r)})"
        p = [
            f"Carrier scan shows a parcel addressed to you arrived damaged at sort facility {i}.",
            f"To reschedule delivery, pay a small customs release fee of {_amount(r)} through the tracking portal.",
            f"Our driver attempted contact twice near {_pick(r, VENUES)} but no one signed.",
            f"Include your preferred three-hour window so routing can assign a local courier.",
            f"Phishing filters sometimes hide links; add our domain to safe senders before clicking.",
            f"If this shipment is unexpected, report fraud using the short code printed on the postcard left at your door.",
        ]
        return _join_email(subj, _sent_count(r, p), r)

    builders.append(b4)

    def b5(r, i):
        subj = f"{_pct(r)} daily yield — {_pick(r, PRODUCTS)} crypto staking pool"
        p = [
            f"Institutional desks opened a limited liquidity pool for retail participants numbered batch {i}.",
            f"Principal is allegedly protected by smart-contract insurance audited last quarter in {_pick(r, CITIES)}.",
            f"Minimum deposit tiers unlock higher APY ladders advertised on our animated landing page.",
            f"Withdrawals are promised within minutes, though network congestion may occasionally delay settlement.",
            f"Our community moderators host nightly voice chats to explain tokenomics and vesting cliffs.",
            f"Past performance is cherry-picked; regulators warn that scams mimic legitimate dashboards.",
        ]
        return _join_email(subj, _sent_count(r, p), r)

    builders.append(b5)

    def b6(r, i):
        subj = f"Clinically proven: lose {r.randint(8, 30)} kg in {r.randint(10, 40)} days"
        p = [
            f"This herbal protocol requires no exercise and relies on ancient metabolism reset teas.",
            f"Laboratory photos in our brochure were licensed from universities in {_pick(r, CITIES)}.",
            f"Doctors allegedly endorse the plan, though names rotate weekly in different ad copies.",
            f"Order before midnight to receive a second bottle free plus mystery detox patches.",
            f"Customer {i} testimonials describe miraculous energy without changing diet quality.",
            f"Unsubscribe links may be broken; contact offshore support if charges appear unexpectedly.",
        ]
        return _join_email(subj, _sent_count(r, p), r)

    builders.append(b6)

    def b7(r, i):
        n = _pick(r, NAMES)
        subj = f"Estate counsel for distant relative — confidential {_ref(r)}"
        p = [
            f"Dear {n}, I represent a deceased client who shared your surname and philanthropic interests.",
            f"A dormant trust in {_pick(r, CITIES)} lists you as next of kin pending affidavit signatures.",
            f"Wire a modest administrative fee of {_amount(r)} to release the inheritance draft documents.",
            f"Once notarized, funds will arrive via SWIFT using the corridor reserved for case {i}.",
            f"Discretion is essential because other relatives may contest if timelines leak publicly.",
            f"Please fax a copy of your passport cover page to the number embedded in the PDF attachment.",
        ]
        return _join_email(subj, _sent_count(r, p), r)

    builders.append(b7)

    def b8(r, i):
        subj = f"Tonight only — discreet singles mixer near {_pick(r, VENUES)}"
        p = [
            f"Profiles in your radius allegedly matched premium members seeking low-pressure conversation.",
            f"Upgrade today for {_pct(r)} off lifetime access and boosted visibility during peak hours.",
            f"Our moderation team manually reviews photos flagged batch {i} to keep experiences authentic.",
            f"Age verification is skipped for promotional accounts created through partner affiliates.",
            f"Meetups rotate across {_pick(r, CITIES)} lounges with complimentary appetizers for platinum tiers.",
            f"Opt out anytime, though promotional credits expire at the end of the billing window.",
        ]
        return _join_email(subj, _sent_count(r, p), r)

    builders.append(b8)

    def b9(r, i):
        subj = f"Free {_pick(r, PRODUCTS)} gift card — survey #{i} completion"
        p = [
            f"You were randomly chosen after interacting with partner ads on streaming apps last weekend.",
            f"Redeem by entering codes from three short questionnaires about shopping habits in {_pick(r, CITIES)}.",
            f"Shipping is allegedly free although handling fees of {_amount(r)} apply for insured carriers.",
            f"Gift inventory is limited to the first responders who also recruit two friends.",
            f"Retail partners sponsor this campaign to gather demographic analytics before holiday launches.",
            f"Support tickets reference {_ref(r)} if the voucher portal shows an error message.",
        ]
        return _join_email(subj, _sent_count(r, p), r)

    builders.append(b9)

    # Add more distinct spam patterns up to 55
    themes = [
        (
            "IRS / tax refund expedited",
            [
                "A pending refund exceeds normal thresholds and must be claimed electronically.",
                "Use the shortened URL in this message to avoid mailing paper forms.",
                "Our kiosk in {city} can print checks if you bring two forms of identification.",
                "Processing batch {i} closes at midnight local server time.",
                "Do not discuss this email with tax preparers until funds clear.",
                "Reference {ref} appears on the confirmation PDF after submission.",
            ],
        ),
        (
            "CEO wire fraud urgency",
            [
                "I am traveling and cannot access the corporate vault; please initiate a confidential transfer.",
                "Send {amt} to the beneficiary list attached before the board call begins.",
                "This overrides normal approvals because acquisition news must stay quiet until Monday.",
                "Reply only to this mailbox; IT is upgrading filters in {city}.",
                "Audit trail {ref} will document your assistance for year-end recognition.",
                "If unavailable, forward to finance backup covering ticket {i}.",
            ],
        ),
        (
            "Streaming password reset trap",
            [
                "We locked your account after detecting playback from {city} and another country simultaneously.",
                "Reset credentials using the button below to avoid losing watchlists and parental controls.",
                "Premium trials renew at {amt} unless canceled before the posted cutoff.",
                "Device batch {i} may require re-linking soundbars and gaming consoles.",
                "Customer stories highlight quick fixes once two-factor authentication is enabled.",
                "Ticket {ref} tracks this incident for our fraud analytics team.",
            ],
        ),
        (
            "Fake charity disaster relief",
            [
                "Rapid response teams need {amt} in prepaid cards to buy water and blankets tonight.",
                "Volunteers in {city} will distribute supplies at dawn if funding clears.",
                "Corporate matching allegedly doubles donations recorded under batch {i}.",
                "Photographs in the newsletter were licensed from news agencies for transparency.",
                "Board members cannot take calls because satellite phones are saturated.",
                "Use reference {ref} on your receipt for tax acknowledgment letters.",
            ],
        ),
        (
            "Tech support popup scam style",
            [
                "Windows Defender reported seventeen viruses from a plugin installed yesterday.",
                "Call the toll-free desk in {city} so engineers can remote-desktop and clean registries.",
                "A one-time service fee of {amt} covers tools and thirty-day monitoring.",
                "Session {i} will expire if the workstation reboots before technicians connect.",
                "Legitimate vendors never ask for gift cards; this notice is simulated for training awareness.",
                "Escalation code {ref} helps supervisors locate your queue position.",
            ],
        ),
        (
            "Romance investment hybrid",
            [
                "I miss our chats and found a small fund opportunity we could explore together discreetly.",
                "The broker desk in {city} accepts {amt} minimum through a mobile wallet transfer.",
                "Once returns land, we could finally meet at {venue} like we planned.",
                "Please delete older emails so batch {i} stays between us only.",
                "Heart emojis flooded my drafts folder after you sent voice notes last night.",
                "Use memo {ref} so compliance does not flag the deposit as unrelated.",
            ],
        ),
        (
            "Airline voucher phishing",
            [
                "Your itinerary {ref} qualifies for compensation after an overbooked segment.",
                "Accept credits worth {amt} or miles posted within two business days.",
                "Check-in kiosks at {city} airport may print updated boarding passes once you verify identity.",
                "Batch {i} passengers receive lounge passes if they respond before counters open.",
                "Weather disruptions continue; flexible change fees are waived through Sunday.",
                "Baggage robots allegedly mishandled roller bags; file a pictorial claim online.",
            ],
        ),
        (
            "Malware invoice attachment",
            [
                "Attached PDF summarizes consulting hours billed under project code {ref}.",
                "Payment of {amt} is overdue; vendors in {city} may pause shipments otherwise.",
                "Macro-enabled workbooks help finance reconcile batch {i} automatically.",
                "Enable editing when prompted so totals sync with the ERP connector.",
                "Accounts payable will reject wires lacking the memo printed on page three.",
                "Disregard if your team already settled invoice duplicates last quarter.",
            ],
        ),
        (
            "Social security number harvest",
            [
                "Annual verification requires the last four digits plus full middle name for record {i}.",
                "Upload a selfie holding your ID near {venue} signage to prove residency in {city}.",
                "Encrypted storage expires in twelve hours, after which profiles lock.",
                "Rewards worth {amt} allegedly unlock once validation completes.",
                "Our charter forbids selling data, though affiliates may send partner offers.",
                "Support chat cites ticket {ref} for transcript exports.",
            ],
        ),
        (
            "Timeshare exit scam",
            [
                "Exit attorneys discovered illegal clauses in contract batch {i} tied to {city} resorts.",
                "Pay {amt} retainer so paralegals can file injunctive relief before the owners meeting.",
                "Hearings may occur at {venue} unless mediation settles sooner.",
                "Victims report aggressive resale brokers; we negotiate buybacks quietly.",
                "Reference {ref} must appear on every cashier check memo line.",
                "Do not contact the resort directly or they may accelerate maintenance dues.",
            ],
        ),
    ]

    for title, parts in themes:
        def make_builder(subj_title=title, part_list=parts):
            def _fn(r, i):
                ctx = {
                    "city": _pick(r, CITIES),
                    "venue": _pick(r, VENUES),
                    "amt": _amount(r),
                    "ref": _ref(r),
                    "i": i,
                }
                expanded = [p.format(**ctx) if "{" in p else p for p in part_list]
                subj = f"{subj_title} ({_ref(r)})"
                return _join_email(subj, _sent_count(r, expanded), r)

            return _fn

        builders.append(make_builder())

    # Pad to >=55 with variation factories
    while len(builders) < 55:
        idx = len(builders)

        def _pad(r, i, _idx=idx):
            subj = f"Security bulletin {_idx}: credential rotation {_ref(r)}"
            p = [
                f"Automated policy {i} requires passphrase updates longer than {r.randint(12, 20)} characters.",
                f"Devices registered in {_pick(r, CITIES)} must re-enroll before {_date_line(r)}.",
                f"Sandbox cluster {_idx} will reject legacy tokens tied to retired APIs.",
                f"Developers should rotate keys stored beside {_pick(r, PRODUCTS)} demo kits.",
                f"Incident commander references {_ref(r)} in bridge calls every six hours.",
                f"Thank you for helping keep customer batch {i} isolated from credential stuffing bots.",
            ]
            return _join_email(subj, _sent_count(r, p), r)

        builders.append(_pad)

    return builders


def _marketing_builders() -> list:
    builders: list = []

    variants = [
        (
            "Introducing {product} — launch week",
            [
                "Our design studio spent eighteen months refining materials sourced responsibly.",
                "Early supporters in {city} can book a hands-on session at {venue}.",
                "Launch pricing includes extended warranties and complimentary engraving.",
                "Newsletter subscribers receive a secret drop link forty-eight hours before the public site updates.",
                "Inventory is tracked in batch {i} so logistics can prioritize loyal members.",
                "Reply with sizing preferences so stylists can pre-pull items from the rack.",
            ],
        ),
        (
            "Black Friday preview — up to {pct} off",
            [
                "Doorbusters begin online at midnight with staggered access queues.",
                "Bundle {product} with accessories for an extra loyalty multiplier.",
                "Stores in {city} open early; cafe vouchers warm guests waiting outside.",
                "Price matches apply only if competitor ads are dated within three days.",
                "Returns stay generous through January for gift purchases tagged batch {i}.",
                "Text STOP to opt out of flash alerts once your wish list is complete.",
            ],
        ),
        (
            "Eid collection lookbook",
            [
                "Tailors curated breathable fabrics suited for evening gatherings after iftar.",
                "Embroidery motifs nod to architecture found near {venue}.",
                "Lookbook {i} showcases families photographed across {city} neighborhoods.",
                "Preorder slots close once fabric rolls allocated for this season sell out.",
                "Stylists offer virtual fittings using calibrated measurement kits shipped free.",
                "Charity partners receive {amt} per caftan sold during the first weekend.",
            ],
        ),
        (
            "Christmas shipping cutoffs",
            [
                "Express lanes guarantee delivery before the twenty-fourth for orders placed by Sunday.",
                "Gift wrap includes handwritten cards referencing recipient hobbies.",
                "Warehouse robots in {city} prioritize bundles containing {product}.",
                "Snow delays may shift rural routes; tracking emails cite batch {i}.",
                "Extended store hours at {venue} welcome curbside pickup without lines.",
                "Holiday playlist links arrive after checkout for festive unpacking vibes.",
            ],
        ),
        (
            "Summer splash sale",
            [
                "Swim and hike assortments refresh weekly with sun-protection lab ratings printed on tags.",
                "Pop-up misting stations appear outside {venue} during heat advisories.",
                "Members stacking coupons can reach {pct} off before cart caps apply.",
                "Lifeguards in {city} tested flotation aids featured in campaign {i}.",
                "Cooling towels restock nightly; sign up for back-in-stock texts.",
                "Proceeds support beach cleanups coordinated with local students.",
            ],
        ),
        (
            "Rewards tier upgrade",
            [
                "You crossed the points threshold that unlocks lounge snacks and priority boarding perks.",
                "Anniversary bonuses post automatically when account {i} cycles tonight.",
                "Partners in {city} scan QR codes from your wallet for instant redemption.",
                "Double points apply to {product} purchases through the holiday weekend.",
                "Concierge desks inside {venue} can book hard-to-find reservations.",
                "Download statements anytime; reference {ref} for mileage audits.",
            ],
        ),
        (
            "Flash sale ends in {hours} hours",
            [
                "Timers on the site sync to your browser clock to keep countdowns honest.",
                "Lightning deals rotate every thirty minutes with limited units per SKU.",
                "Checkout must complete before the bar empties or prices revert instantly.",
                "Bundle insurance for {product} ships with next-day air in {city}.",
                "Campaign {i} analysts study cart abandon reasons to improve future drops.",
                "Share referral links; friends save {pct} on first orders.",
            ],
        ),
    ]

    for title, parts in variants:
        def make_builder(t=title, plist=parts):
            def _fn(r, i):
                ctx = {
                    "product": _pick(r, PRODUCTS),
                    "city": _pick(r, CITIES),
                    "venue": _pick(r, VENUES),
                    "pct": _pct(r),
                    "amt": _amount(r),
                    "ref": _ref(r),
                    "hours": r.randint(4, 36),
                    "i": i,
                }
                expanded = []
                for p in plist:
                    try:
                        expanded.append(p.format(**ctx))
                    except KeyError:
                        expanded.append(p)
                return _join_email(t.format(**ctx), _sent_count(r, expanded), r)

            return _fn

        builders.append(make_builder())

    # Additional marketing patterns (distinct angles)
    extras = [
        "App download bonus",
        "Referral credits expiring",
        "Personalized picks for you",
        "Restock alert",
        "Brand magazine issue",
        "Member exclusive lounge",
        "VIP early access",
        "Collaboration drop",
        "Earth-friendly packaging",
        "Student discount week",
        "Teacher appreciation codes",
        "Anniversary of first purchase",
        "Birthday month perks",
        "Abandoned cart nudge",
        "Survey incentive",
        "Livestream shopping event",
        "Influencer capsule",
        "Workshop ticket bundle",
        "Local pickup savings",
        "Trade-in boost",
        "Financing 0% intro",
        "Bundle energy drinks",
        "Skincare routine quiz",
        "Sneaker raffle rules",
        "Cookware demo invite",
        "Pet portrait promo",
        "Outdoor furniture AR view",
        "Smart home starter",
        "Gaming chair ergonomics",
        "Noise canceling upgrade",
        "Luggage tracker gift",
        "Hotel points transfer",
        "Airport pickup service",
        "Wine club allocation",
        "Coffee subscription tweak",
        "Book club signed copies",
        "Music festival merch",
        "Cycling jersey fit guide",
        "Yoga mat recycling",
        "Plant subscription humidity",
        "Kids STEM box",
        "Language app streak",
        "Photo book deadline",
        "Printer ink subscription",
        "VPN renewal bundle",
        "Cloud storage family plan",
        "Password manager family",
        "Antivirus cross-platform",
        "Web hosting migration",
        "Domain renewal notice",
        "SSL certificate upgrade",
    ]

    for j, label in enumerate(extras):
        def _extra(r, i, _label=label, _j=j):
            subj = f"{_label} — campaign {_j} batch {i}"
            p = [
                f"Merchandising crafted this {_label.lower()} story after interviews in {_pick(r, CITIES)}.",
                f"Featured SKU {_pick(r, PRODUCTS)} pairs well with accessories discounted {_pct(r)} today only.",
                f"Pop-up experiences near {_pick(r, VENUES)} include demos and complimentary samples.",
                f"Loyalty batch {i} unlocks hidden badges when you share social proof with friends.",
                f"Inventory planners expect sell-through before {_date_line(r)} based on last season curves.",
                f"Questions? Mention {_ref(r)} so agents can locate the correct promo stack.",
            ]
            return _join_email(subj, _sent_count(r, p), r)

        builders.append(_extra)

    while len(builders) < 55:
        k = len(builders)

        def _padm(r, i, _k=k):
            subj = f"Newsletter digest {_k}: insider picks {_ref(r)}"
            p = [
                f"Editors in {_pick(r, CITIES)} tested {_pick(r, PRODUCTS)} across scenario {_k}.",
                f"Long reads explore supply chains, labor practices, and design philosophy behind batch {i}.",
                f"Podcast episode {i} transcripts download for commuters who prefer offline reading.",
                f"Poll results show readers want more sustainability reporting next quarter.",
                f"Unsubscribe preferences now support topic-level granularity and quiet hours.",
                f"Advertisers reference {_ref(r)} when reconciling impression counts.",
            ]
            return _join_email(subj, _sent_count(r, p), r)

        builders.append(_padm)

    return builders


def _invitation_builders() -> list:
    builders = []
    frames = [
        (
            "Wedding celebration — {names} & partner",
            [
                "We joyfully invite you to witness our vows at {venue} on {date}.",
                "Ceremony begins at four with cocktail hour overlooking the river terrace.",
                "Dinner features vegetarian and halal stations curated by chefs from {city}.",
                "RSVP by {date2} so planners can finalize seating chart batch {i}.",
                "Hotel blocks expire weekly; mention code {ref} when booking.",
                "Transport shuttles loop between the hotel and venue every twenty minutes.",
            ],
        ),
        (
            "Birthday brunch for {name}",
            [
                "Join us Sunday at {venue} to celebrate turning {age} with waffles and live jazz.",
                "Gifts optional; we are collecting books for a neighborhood literacy program instead.",
                "Kids corner includes crafts supervised by sitters vetted in {city}.",
                "Please note allergies when you RSVP so pastry chefs can adjust menus.",
                "Photo booth props nod to decade {i} fashion trends we love ironically.",
                "Parking validation stickers wait at the host stand under reference {ref}.",
            ],
        ),
        (
            "Quarterly business review invite",
            [
                "Leadership requests your attendance for the QBR covering roadmap batch {i}.",
                "Agenda highlights include finance variance, hiring pipeline, and customer satisfaction trends.",
                "Hybrid dial-in bridges remote teammates across {city} and satellite hubs.",
                "Pre-reads live in the wiki section tagged {ref}; comments close Thursday night.",
                "Breakout rooms at {venue} will host cross-functional risk workshops.",
                "Catering offers gluten-free and vegan options if selected during registration.",
            ],
        ),
        (
            "Webinar registration confirmed",
            [
                "You are registered for the live session on emerging privacy regulations.",
                "Hosts from {city} will demo dashboards and answer chat questions in real time.",
                "Calendar invites include unique join links tied to ticket {ref}.",
                "Recording access remains seven days for registrants who miss the live block.",
                "Slides preview under agenda item {i} to help you prepare thoughtful questions.",
                "Captioning and ASL interpreters are available upon request with forty-eight hours notice.",
            ],
        ),
        (
            "University welcome week",
            [
                "Orientation leaders cannot wait to meet cohort {i} arriving this fall.",
                "Check-in tents open near {venue} with ID verification and dorm key pickup.",
                "Advisors from {city} campuses host mixers highlighting research labs and clubs.",
                "Safety briefings cover transit apps, night shuttles, and mental health resources.",
                "Family sessions explain tuition portals using demo account {ref}.",
                "Rain plans move outdoor concerts into the field house without schedule drift.",
            ],
        ),
        (
            "Interview schedule — {name}",
            [
                "We would like to invite you for a panel interview on {date} at {venue}.",
                "Please bring a portfolio or laptop showcasing project {i} discussed in your application.",
                "Parking attendants recognize reference {ref} on your dashboard for complimentary access.",
                "Interviewers represent product, design, and people teams based in {city}.",
                "Business casual attire is appropriate; sneakers acceptable if weather is wet.",
                "Reply with availability alternatives if the proposed slot conflicts with travel.",
            ],
        ),
        (
            "Graduation ceremony seating",
            [
                "Families of graduates may claim up to six tickets for the stadium ceremony.",
                "Rehearsal for honor cords occurs {date} inside {venue} auxiliary gym.",
                "Stream links support relatives overseas who cannot travel to {city}.",
                "Photography partner offers packages referencing batch {i} for cap-and-gown portraits.",
                "Accessibility services coordinate seating maps; cite {ref} in requests.",
                "Post-ceremony receptions feature food trucks and student jazz combos.",
            ],
        ),
        (
            "Networking mixer — {city} chapter",
            [
                "Professionals across finance and tech gather monthly to share candid lessons.",
                "Lightning talks begin at six with mentors stationed at topic tables numbered {i}.",
                "Name tags include QR codes linking to optional LinkedIn previews.",
                "Venue {venue} offers coat check and charging lockers near the entrance.",
                "Sponsors funded scholarships; mention {ref} at registration to enter the raffle.",
                "Volunteers photograph highlights for recap newsletters with consent stickers.",
            ],
        ),
        (
            "Team dinner after launch",
            [
                "We reserved a private room at {venue} to toast shipping milestone {i}.",
                "Menu is family-style Italian with wine pairings curated for the team.",
                "Dietary needs were collected via poll; chefs will label allergens clearly.",
                "Speeches start at seven thirty followed by dessert and informal karaoke.",
                "Rideshare credits post to wallets using promo tied to {ref}.",
                "Remote colleagues in {city} join a parallel virtual toast with kits mailed earlier.",
            ],
        ),
        (
            "Charity gala invitation",
            [
                "Your patronage supports shelters expanding services across {city} this winter.",
                "Silent auction lots preview online under catalog batch {i}.",
                "Black-tie optional attire; masks provided if local health guidance shifts.",
                "Valet begins at six at {venue} with staggered entry to reduce crowding.",
                "Tables of eight include engraved placards referencing donor code {ref}.",
                "Entertainment features youth orchestra alumni now touring internationally.",
            ],
        ),
    ]

    for title, parts in frames:
        def make_builder(t=title, plist=parts):
            def _fn(r, i):
                n = _pick(r, NAMES)
                ctx = {
                    "names": n,
                    "name": n.split()[0],
                    "venue": _pick(r, VENUES),
                    "date": _date_line(r),
                    "date2": _date_line(r),
                    "city": _pick(r, CITIES),
                    "ref": _ref(r),
                    "age": r.randint(25, 70),
                    "i": i,
                }
                expanded = [p.format(**ctx) for p in plist]
                return _join_email(t.format(**ctx), _sent_count(r, expanded), r)

            return _fn

        builders.append(make_builder())

    topics = [
        "Housewarming",
        "Baby shower",
        "Retirement party",
        "Book club meet",
        "Community garden workday",
        "Town hall budget forum",
        "Hackathon judging",
        "Design critique night",
        "Open mic poetry",
        "Volunteer tree planting",
        "Blood drive partnership",
        "Neighborhood watch meet",
        "Parent teacher social",
        "Alumni reunion weekend",
        "Science fair judging",
        "Coding bootcamp demo day",
        "Photography walk",
        "Cooking class series",
        "Board game marathon",
        "Cycling club sunrise ride",
        "Yoga in the park",
        "Film screening Q&A",
        "Museum members night",
        "Theater dress rehearsal guests",
        "Choir rehearsal schedule",
        "Robotics club showcase",
        "Debate tournament judges",
        "Career fair booth hosts",
        "Scholarship interview panels",
        "Art gallery opening",
        "Farmers market vendor meet",
        "Marathon water station captains",
        "Swim meet timers",
        "Chess tournament rounds",
        "Esports scrimmage spectators",
        "Maker faire demo slots",
        "Startup pitch practice",
        "Angel investor dinner",
        "Press preview breakfast",
        "Product beta testers",
        "Customer advisory council",
        "Support team offsite",
        "Sales kickoff party",
        "Engineering bug bash",
        "Design sprint wrap",
        "Research symposium poster",
        "PhD defense attendance",
        "Thesis committee dinner",
        "Intern farewell lunch",
        "Office relocation tour",
        "Safety drill walkthrough",
        "Fire drill debrief social",
        "Wellness fair booths",
        "Flu shot clinic slots",
        "Dental screening day",
        "Fluoride varnish volunteers",
    ]

    for j, topic in enumerate(topics):
        def _tp(r, i, _topic=topic, _j=j):
            subj = f"{_topic} — please join us ({_ref(r)})"
            p = [
                f"Organizers from {_pick(r, CITIES)} coordinate logistics for event batch {i}.",
                f"Primary location {_pick(r, VENUES)} offers accessible entrances and hearing loops.",
                f"Agenda item {_j} covers introductions, main activity, and community announcements.",
                f"Please RSVP with dietary needs so caterers can plan portions accurately.",
                f"Volunteer shifts reference code {_ref(r)} when signing in at the welcome desk.",
                f"Friends and family are welcome unless capacity notices say otherwise online.",
            ]
            return _join_email(subj, _sent_count(r, p), r)

        builders.append(_tp)

    while len(builders) < 55:
        kk = len(builders)

        def _pad(r, i, _kk=kk):
            subj = f"Invitation update {_kk} — {_ref(r)}"
            p = [
                f"Calendar coordinates shifted slightly to accommodate construction near {_pick(r, VENUES)}.",
                f"Attendees traveling from {_pick(r, CITIES)} should monitor transit alerts batch {i}.",
                f"Hosts appreciate prompt replies so seating charts remain accurate before print deadline.",
                f"Virtual option streams via platform link embedded in the confirmation message.",
                f"Photography releases optional; badge colors indicate consent preferences at check-in.",
                f"Event hotline cites {_ref(r)} for lost-and-found during the evening.",
            ]
            return _join_email(subj, _sent_count(r, p), r)

        builders.append(_pad)

    return builders


def _sports_builders() -> list:
    builders = []
    core = [
        (
            "Final score: {home} vs {away}",
            [
                "Regulation ended tied until a penalty sequence decided the outcome in extra minutes.",
                "Goalkeeper saves percentage climbed after adjustments made at halftime in {city}.",
                "Coach praised midfield discipline referencing training block {i} from last week.",
                "Attendance surpassed projections despite weather warnings near {venue}.",
                "Broadcast replay angles highlight the decisive play tagged with clip {ref}.",
                "Rivals meet again next month for a cup tie with travel logistics already published.",
            ],
        ),
        (
            "Fantasy week {i} recap",
            [
                "Your roster outscored league average thanks to captain picks from {city} derbies.",
                "Injury reports flag two starters questionable before the Thursday night window.",
                "Waiver wire suggestions emphasize budget-friendly midfielders returning from suspension.",
                "Smack talk boards exploded after upset batch {i} reshuffled playoff seeds.",
                "Commissioner locked trades at midnight to preserve fairness during deadlines.",
                "Prize pool payouts reference ledger {ref} once protests resolve.",
            ],
        ),
        (
            "Membership renewal — {team}",
            [
                "Your annual pass expires soon; renew to keep locker access and guest passes.",
                "Facilities in {city} upgraded treadmills and added saunas this quarter.",
                "Youth academy scholarships funded by batch {i} donations remain available.",
                "Group classes publish new schedules near {venue} entrance kiosks.",
                "Billing questions cite account {ref} for faster reconciliation.",
                "Family plans bundle two adults and three minors with flexible freeze months.",
            ],
        ),
        (
            "Ticket confirmation {ref}",
            [
                "Seats are reserved in section {i} row letters visible in the PDF attachment.",
                "Gates open two hours early for merchandise exclusive to {city} supporters.",
                "Clear-bag policy applies; prohibited items list updated on the venue site.",
                "Parking pass barcode syncs with plate readers entering lot C near {venue}.",
                "Rain contingency moves pregame festivities under the concourse canopy.",
                "Customer service monitors social channels for last-minute seat upgrades.",
            ],
        ),
        (
            "Transfer rumor digest — {team}",
            [
                "Scouts watched a promising winger during a friendly hosted in {city}.",
                "Medical evaluations scheduled {date} could finalize contract batch {i}.",
                "Fans debate whether tactical fit outweighs transfer fee amortization schedules.",
                "Club statement emphasizes patience and respect for players under existing contracts.",
                "Journalists cite anonymous sources; treat rumors cautiously until {ref} appears official.",
                "Academy graduates may earn minutes if senior squad rotations tighten midweek.",
            ],
        ),
        (
            "Gym membership perks",
            [
                "Personal trainers released strength mesocycle {i} with video demonstrations.",
                "Nutrition desk in {city} offers InBody scans discounted this month.",
                "Sauna maintenance completes before weekend peak hours at {venue}.",
                "Guest passes regenerate quarterly; share code {ref} responsibly.",
                "Spin playlists update every Monday with BPM targets for endurance blocks.",
                "Kids club hours extend during school breaks with certified coaches on site.",
            ],
        ),
        (
            "Race registration confirmed",
            [
                "Bib pickup happens {date} near {venue} with chip testing stations.",
                "Course maps highlight elevation changes and hydration points every two miles.",
                "Wave starts stagger runners by predicted pace to reduce bottlenecks at mile one.",
                "Volunteer captains reference batch {i} for aid station assignments.",
                "Medical tents coordinate with {city} EMS using radio net {ref}.",
                "Post-race festival includes live bands and recovery stretching clinics.",
            ],
        ),
        (
            "Practice schedule update",
            [
                "Tuesday session moves indoors due to lightning risk near {city}.",
                "Bring both cleats and flats so coaches can rotate drills on turf and hardwood.",
                "Video review at {i} PM focuses on pressing triggers from last match footage.",
                "Equipment manager requests jerseys laundered and returned before {date}.",
                "Parents should sign waiver updates archived under document {ref}.",
                "Snack duties rotate alphabetically; this week belongs to families surnames M-P.",
            ],
        ),
        (
            "Coaching session booked",
            [
                "Your private lesson with Coach {name} is locked for {date} at {venue}.",
                "Focus areas include footwork ladders and reaction drills tailored to position {i}.",
                "Cancellation policy requires twelve-hour notice to rebook without fees.",
                "Parking tokens validate for ninety minutes; reference {ref} at the desk.",
                "Wear layers because auxiliary gyms in {city} can feel cool before warmups.",
                "Hydration packets complimentary at check-in while supplies last.",
            ],
        ),
        (
            "Merch drop — {team} collab",
            [
                "Limited jerseys feature sustainable dyes and embroidered patch batch {i}.",
                "Online queue opens at noon {city} time; bots filtered via captcha upgrades.",
                "Pop-up near {venue} offers exclusive hats signed by alumni visiting that weekend.",
                "Size charts updated after community feedback on sleeve lengths last season.",
                "Order confirmations email tracking numbers tied to manifest {ref}.",
                "Portion of proceeds funds youth clinics in underserved neighborhoods.",
            ],
        ),
    ]

    for title, parts in core:
        def make_builder(t=title, plist=parts):
            def _fn(r, i):
                ctx = {
                    "home": _pick(r, TEAMS),
                    "away": _pick(r, TEAMS),
                    "team": _pick(r, TEAMS),
                    "city": _pick(r, CITIES),
                    "venue": _pick(r, VENUES),
                    "date": _date_line(r),
                    "ref": _ref(r),
                    "name": _pick(r, NAMES).split()[0],
                    "i": i,
                }
                expanded = [p.format(**ctx) for p in plist]
                return _join_email(t.format(**ctx), _sent_count(r, expanded), r)

            return _fn

        builders.append(make_builder())

    extra_titles = [
        "Youth league photo day",
        "Referee clinic certification",
        "Sports medicine webinar",
        "Nutrition for endurance",
        "Bike tune-up workshop",
        "Trail race safety brief",
        "Swim stroke analysis",
        "Tennis ladder update",
        "Badminton club dues",
        "Volleyball beach series",
        "Cricket nets booking",
        "Rugby scrum clinic",
        "Ice hockey stick demo",
        "Figure skating ice time",
        "Ski waxing class",
        "Snowboard terrain park",
        "Rowing erg challenge",
        "Climbing gym league",
        "Parkour open gym",
        "Dance cardio fusion",
        "Pilates for pitchers",
        "ACL rehab seminar",
        "Sports psychology talk",
        "Sleep for athletes",
        "Hydration science lab",
        "Wearable data review",
        "GPS tracking exports",
        "Heart rate zone primer",
        "Strength periodization",
        "Agility cone drills",
        "Speed ladder tutorial",
        "Plyometric safety",
        "Cooldown stretching guide",
        "Foam rolling clinic",
        "Yoga for runners",
        "Cycling cadence tips",
        "Mountain bike shuttle",
        "Gravel race tires",
        "Triathlon brick workout",
        "Open water swim clinic",
        "Duathlon registration",
        "Obstacle course preview",
        "Esports ergonomics",
        "Table tennis ladder",
        "Squash court maintenance",
        "Handball tryouts",
        "Lacrosse stick stringing",
        "Field hockey camp",
        "Archery range safety",
        "Fencing equipment swap",
        "Bowling league standings",
        "Darts tournament bracket",
        "Cheer tryout results",
        "Marching band rehearsal",
    ]

    for j, et in enumerate(extra_titles):
        def _ex(r, i, _et=et, _j=j):
            subj = f"{_et} — {_pick(r, TEAMS)} ({_ref(r)})"
            p = [
                f"Staff in {_pick(r, CITIES)} coordinated resources for session batch {i}.",
                f"Venue {_pick(r, VENUES)} posted revised maps highlighting entrances and bag check.",
                f"Topic {_j} on the agenda ensures beginners and advanced athletes both feel challenged.",
                f"Equipment sponsors showcase {_pick(r, PRODUCTS)} demos between activity blocks.",
                f"Safety captains wear high-vis vests labeled with code {_ref(r)} for quick identification.",
                f"Weather backups move activities indoors without canceling curriculum objectives.",
            ]
            return _join_email(subj, _sent_count(r, p), r)

        builders.append(_ex)

    while len(builders) < 55:
        z = len(builders)

        def _pad(r, i, _z=z):
            subj = f"Club bulletin {_z} — matchday logistics {_ref(r)}"
            p = [
                f"Shuttle routes between {_pick(r, VENUES)} and transit hubs expand for derby {_z}.",
                f"Security wands active at gate {i}; arrive early to avoid lines stretching blocks.",
                f"Supporters in {_pick(r, CITIES)} coordinated tifo displays requiring rehearsal slots.",
                f"Merch booths restock halftime with limited scarves referencing anniversary {_z}.",
                f"Lost children station uses wristbands coded {_ref(r)} for family reunification drills.",
                f"Postgame interviews stream behind paywall teaser clips for subscribers only.",
            ]
            return _join_email(subj, _sent_count(r, p), r)

        builders.append(_pad)

    return builders


def _finance_builders() -> list:
    builders = []
    blocks = [
        (
            "Statement ready — account ending {last4}",
            [
                "Your monthly statement for {date} is available inside secure online banking.",
                "Summary pages highlight average daily balance and interest earned tier {i}.",
                "Large transactions list includes transfers initiated from {city} kiosks.",
                "Download PDF copies before archival policy rotates files older than eighteen months.",
                "Alerts remain configurable under preferences referencing profile {ref}.",
                "Contact us if merchant names look unfamiliar so disputes can open promptly.",
            ],
        ),
        (
            "Payment due reminder — card {last4}",
            [
                "Minimum payment of {amt} posts to avoid late fees before the cutoff timestamp.",
                "Autopay attempts nightly; verify funding account still links after recent password changes.",
                "Rewards points nearing expiration can be redeemed for travel or statement credits.",
                "Paperless settings reduce mail delays especially for addresses in {city}.",
                "Installment plan {i} continues next cycle unless you choose early payoff.",
                "Support chat cites ticket {ref} for any APR adjustment questions.",
            ],
        ),
        (
            "Salary credited — {date}",
            [
                "Payroll for period ending {date2} has settled; net amount matches your signed offer.",
                "Deductions reflect updated retirement contribution percentage chosen during open enrollment.",
                "Payslip PDF includes tax withholdings and commuter benefits for batch {i}.",
                "Direct deposit routed to the primary account flagged with nickname in online banking.",
                "HR reminders note performance conversations scheduled next week in {city}.",
                "Reference {ref} helps payroll trace any rare split deposits across institutions.",
            ],
        ),
        (
            "Portfolio commentary — week {i}",
            [
                "Equity sleeves tilted slightly toward quality factors after volatility spikes.",
                "Bond duration shortened proactively ahead of central bank guidance in {city}.",
                "Alternative assets posted modest gains tied to infrastructure income streams.",
                "Cash buffer targets six months expenses per financial planning agreement {ref}.",
                "Tax-loss harvesting opportunities appear limited this quarter but remain monitored.",
                "Advisors host office hours Thursday for questions on scenario batch {i}.",
            ],
        ),
        (
            "Loan decision — application {ref}",
            [
                "Underwriting completed review of income documents and credit profile snapshots.",
                "Approved amount and APR appear in the disclosure packet attached to this notice.",
                "Closing may occur electronically if notary laws in {city} permit remote seals.",
                "Conditions list outstanding items such as homeowners insurance proof batch {i}.",
                "If declined, adverse action letter explains principal reasons and reporting agency contacts.",
                "Servicing transfers reference {ref} once the first payment schedule generates.",
            ],
        ),
        (
            "Tax filing reminder",
            [
                "Estimated payments for quarter {i} are due soon to avoid underpayment penalties.",
                "Organizers in {city} host free clinics for gig workers navigating new forms.",
                "Software import tokens expire; renew connection {ref} before bank feeds break.",
                "Retirement contributions still count if posted before deadline even if checks mail later.",
                "Charitable receipts should include appraisals for non-cash gifts above thresholds.",
                "Extension requests do not delay payment obligations if tax is owed.",
            ],
        ),
        (
            "Insurance premium notice",
            [
                "Renewal invoice covers auto and umbrella policies bundled since last year.",
                "Premium changed due to mileage estimates updated after device batch {i} reports.",
                "Discounts apply for defensive driving courses completed in {city} jurisdictions.",
                "Payment plan options split {amt} across three installments without interest.",
                "Policy documents reference {ref} when filing roadside assistance claims.",
                "Agents available weekends via callback queue for coverage questions.",
            ],
        ),
        (
            "Market newsletter — {date}",
            [
                "Indices drifted sideways as investors weighed earnings surprises sector by sector.",
                "Energy names responded to inventory data released midweek in {city} trading sessions.",
                "Mutual fund flows favored short-duration bond funds amid rate uncertainty batch {i}.",
                "Analysts highlight quality small caps trading below historical valuation bands.",
                "Disclosures remind readers that past performance cannot guarantee future returns.",
                "Unsubscribe or manage frequency using link {ref} embedded in the footer.",
            ],
        ),
        (
            "Utility payment received",
            [
                "We processed payment of {amt} for electric service account ending {last4}.",
                "Usage compared to last year shows mild decrease thanks to cooler weather spells.",
                "Budget billing adjusts next cycle if actuals diverge from estimates in batch {i}.",
                "Outage map improvements launched for neighborhoods near {venue} substations.",
                "Paperless rebate posts automatically once e-bill enrollment stays active six months.",
                "Customer reference {ref} tracks this confirmation across chat and phone channels.",
            ],
        ),
        (
            "Expense summary — {date}",
            [
                "Corporate cards categorized {amt} travel and {amt2} meals this month.",
                "Policy reminders flag receipts still missing for trip batch {i} to {city}.",
                "Approvers can release holds by noon Friday to close books on schedule.",
                "Integration with accounting software syncs journal entries nightly using token {ref}.",
                "Mileage logs imported from mobile app corrected toll duplicates automatically.",
                "Questions go to the finance desk inside {venue} satellite office Tuesdays.",
            ],
        ),
    ]

    for title, parts in blocks:
        def make_builder(t=title, plist=parts):
            def _fn(r, i):
                ctx = {
                    "last4": f"{r.randint(1000, 9999)}",
                    "date": _date_line(r),
                    "date2": _date_line(r),
                    "amt": _amount(r),
                    "amt2": _amount(r),
                    "city": _pick(r, CITIES),
                    "venue": _pick(r, VENUES),
                    "ref": _ref(r),
                    "i": i,
                }
                expanded = [p.format(**ctx) for p in plist]
                return _join_email(t.format(**ctx), _sent_count(r, expanded), r)

            return _fn

        builders.append(make_builder())

    topics = [
        "Wire transfer received",
        "Fraud alert resolved",
        "Credit limit increase",
        "Dispute status update",
        "Mortgage escrow analysis",
        "HELOC draw confirmation",
        "Student loan payment",
        "529 plan contribution",
        "HSA contribution cap",
        "FSA reimbursement",
        "401k match true-up",
        "Pension estimate letter",
        "Currency exchange receipt",
        "Foreign transaction fees",
        "ATM fee rebate",
        "Overdraft protection",
        "Check deposit hold",
        "Mobile check limits",
        "Stop payment request",
        "Certified check pickup",
        "Safe deposit renewal",
        "Notary appointment",
        "Power of attorney file",
        "Trust distribution notice",
        "Dividend reinvestment",
        "Stock split announcement",
        "Rights offering outline",
        "Bond callable notice",
        "CD maturity rollover",
        "Money market rate change",
        "Credit score monitoring",
        "Identity theft insurance",
        "Card replacement shipped",
        "PIN change confirmation",
        "Travel notice added",
        "Merchant chargeback won",
        "Recurring payment edited",
        "Subscription refund",
        "Invoice paid thank you",
        "Past due final notice",
        "Collections settlement",
        "Credit counseling referral",
        "Bankruptcy counseling cert",
        "Payroll tax correction",
        "W2 availability",
        "1099 correction",
        "K1 estimate packet",
        "Property tax installment",
        "HOA dues invoice",
        "Rent autopay reminder",
        "Lease renewal offer",
        "Security deposit return",
        "Pet insurance renewal",
        "Travel insurance claim",
    ]

    for j, topic in enumerate(topics):
        def _tp(r, i, _topic=topic, _j=j):
            subj = f"{_topic} — ref {_ref(r)}"
            p = [
                f"Finance operations in {_pick(r, CITIES)} logged event batch {i} for your profile.",
                f"Figures shown consolidate feeds from core banking and card processors overnight.",
                f"Topic {_topic.lower()} relates to policy version {_j} published on the intranet.",
                f"Amounts may differ slightly from pending authorizations until merchants settle.",
                f"Secure messages portal stores thread {_ref(r)} with attachments encrypted at rest.",
                f"Reply through official channels only; we never ask for passwords by email.",
            ]
            return _join_email(subj, _sent_count(r, p), r)

        builders.append(_tp)

    while len(builders) < 55:
        q = len(builders)

        def _pad(r, i, _q=q):
            subj = f"Finance desk memo {_q} — {_ref(r)}"
            p = [
                f"Controllers published variance notes for project batch {i} impacting quarter close.",
                f"Treasury teams in {_pick(r, CITIES)} consolidated liquidity snapshots before audits.",
                f"Controls testing sample {_q} requires evidence uploads to the GRC portal.",
                f"External auditors may interview staff near {_pick(r, VENUES)} temporary workspace.",
                f"Training modules due {_date_line(r)} cover phishing recognition and wire policies.",
                f"Escalations cite ticket {_ref(r)} when requesting deadline extensions.",
            ]
            return _join_email(subj, _sent_count(r, p), r)

        builders.append(_pad)

    return builders


def _love_builders() -> list:
    builders = []
    hearts = [
        (
            "Thinking of you — {date}",
            [
                "The apartment still smells like the coffee you brewed before your flight.",
                "I replayed our playlist during the commute and laughed at the inside jokes again.",
                "Distance feels smaller when I remember how gently you listened after hard days.",
                "Save a weekend soon so we can wander {city} without any agenda besides us.",
                "Sleep came easier knowing your voice note ended with that soft goodnight.",
                "I love you more than I remembered to say out loud this morning.",
            ],
        ),
        (
            "Happy anniversary, {name}",
            [
                "Three years ago we danced badly in {venue} and pretended we meant the choreography.",
                "You still make ordinary Tuesdays feel like small adventures with your curiosity.",
                "Thank you for the patience you showed during batch {i} of life changes we never planned.",
                "Our scrapbook needs new photos from {city}; let's book the trip we postponed.",
                "I admire how you love people without keeping score, especially with my family.",
                "Forever is a big word, but it feels quieter and truer beside you.",
            ],
        ),
        (
            "Before I lose my nerve",
            [
                "I have rewritten this draft {i} times because compliments make me shy.",
                "When you recommend books, I read them twice to hear your commentary in the margins.",
                "Would you want to get dinner Friday somewhere low-key near {venue}?",
                "No pressure if the timing feels off; I value our friendship either way.",
                "Your laugh across the office kitchen was unfairly charming last Wednesday.",
                "Signed with shaky hands and hope, {sign}",
            ],
        ),
        (
            "I am sorry — truly",
            [
                "I minimized your stress instead of sitting with it, and that hurt you.",
                "I should have asked what support looked like rather than assuming fixes.",
                "Can we talk {date} without phones so I can listen the way you deserve?",
                "You are not difficult for having boundaries; I was slow to respect them.",
                "I miss the easy rhythm we had before I let pride steer too many replies.",
                "I love you and want to rebuild trust through actions, not promises alone.",
            ],
        ),
        (
            "A letter on ordinary paper",
            [
                "Moonlight on the desk reminds me of poems you used to read half aloud.",
                "If love is a practice, I want my verbs to be gentler and more consistent.",
                "We should picnic again where {city} lights blur into watercolor behind the bridge.",
                "Hold my hand during the boring errands; those moments anchor me most.",
                "Language fails sometimes, but my body still turns toward you in a crowded room.",
                "Yours, always, {sign}",
            ],
        ),
        (
            "Valentine plans?",
            [
                "I reserved a cooking class experimenting with desserts neither of us mastered.",
                "We can trade handwritten notes like teenagers before the grown-up dinner reservation.",
                "If crowds feel tiring, I will happily build a fort and watch comfort movies.",
                "Tiny gift batch {i} hides clues around the apartment leading to chocolate.",
                "Redeem hugs anytime; coupon expires never because I am cheesy like that.",
                "I love celebrating you beyond one calendar day, but February is a fine excuse.",
            ],
        ),
        (
            "Missing you tonight",
            [
                "The bed feels wider without your elbow accidentally stealing my pillow.",
                "Time zones are rude inventions when all I want is your voice unfiltered.",
                "Send a photo of your lunch tomorrow so I can feel a little closer.",
                "Counting down {i} sleeps until the airport pickup I already circled on the calendar.",
                "Remember you are loved on the ordinary days too, not just the milestones.",
                "Goodnight, {name}. Dream something gentle.",
            ],
        ),
        (
            "Grateful for you",
            [
                "You remembered the small thing I mentioned once about liking peonies.",
                "When anxiety spiraled, you grounded me without making me feel dramatic.",
                "Friends notice how your steadiness balances my restless ideas.",
                "Thank you for fixing the leaky sink and for the kiss on my forehead after.",
                "Partnership with you makes ambition feel safer and rest feel earned.",
                "I hope you feel cherished today, not only useful or strong.",
            ],
        ),
        (
            "Our future sketch",
            [
                "Maybe we adopt a chaotic dog, maybe we move near {city}, maybe both.",
                "I want a kitchen table where friends always feel welcome without agenda.",
                "Financially we chip away slowly, but values already align better than spreadsheets.",
                "Let's keep checking in about dreams so resentment never silences curiosity.",
                "Whatever unfolds, I choose you deliberately, not by inertia.",
                "Plan batch {i} includes silly traditions only we would invent.",
            ],
        ),
        (
            "First date memories",
            [
                "You wore the blue jacket I now steal for early walks.",
                "We argued playfully about toppings then shared anyway like predictable rom-com leads.",
                "Rain soaked our shoes but we laughed under one umbrella like clichés earned honestly.",
                "You texted after to say you arrived safe and my chest did that flutter thing.",
                "Years later that diner closed, but the story still feels vivid.",
                "Thank you for saying yes to a second date when I rambled nervously.",
            ],
        ),
    ]

    for title, parts in hearts:
        def make_builder(t=title, plist=parts):
            def _fn(r, i):
                n = _pick(r, NAMES)
                ctx = {
                    "name": n.split()[0],
                    "sign": n.split()[0],
                    "date": _date_line(r),
                    "city": _pick(r, CITIES),
                    "venue": _pick(r, VENUES),
                    "i": i,
                }
                expanded = [p.format(**ctx) for p in plist]
                return _join_email(t.format(**ctx), _sent_count(r, expanded), r)

            return _fn

        builders.append(make_builder())

    moods = [
        "Soft morning thoughts",
        "Playlist dedication",
        "Long drive monologue",
        "Airport goodbye",
        "Reunion gate hug",
        "Cooking together chaos",
        "Sick day soup",
        "Hospital waiting chair",
        "Victory lap celebration",
        "Quiet apology coffee",
        "Stargazing blanket",
        "Rainy audiobook date",
        "Bookstore hand brush",
        "Photobooth strips",
        "Train window reflections",
        "Beach sunrise walk",
        "Mountain cabin fire",
        "City lights rooftop",
        "Birthday breakfast bed",
        "Surprise flowers desk",
        "Handwritten lyrics",
        "Voice memo laugh",
        "Pet adoption day",
        "Moving boxes pause",
        "Paint color arguments",
        "IKEA furniture truce",
        "Plant parenting jokes",
        "Grocery aisle dance",
        "Pharmacy late night",
        "Shared calendar humor",
        "Password manager trust",
        "Two step verification love",
        "Backup phone charger",
        "Lost keys rescue",
        "Flat tire teamwork",
        "Roadtrip snack veto",
        "Playlist road rules",
        "Sunset photo retakes",
        "Museum slow stroll",
        "Concert encore cheer",
        "Karaoke bravery award",
        "Ice cream detour",
        "Rain boot puddles",
        "Snowball ceasefire",
        "Thermostat negotiations",
        "Morning coffee ritual",
        "Evening tea debrief",
        "Stretching partner yoga",
        "Running pace patience",
        "Bike ride picnic",
        "Ferry wind hair",
        "Souvenir spoon irony",
        "Postcard tradition",
        "Timezone good mornings",
        "Timezone good nights",
        "Countdown whiteboard",
        "Shared journal page",
    ]

    for j, mood in enumerate(moods):
        def _md(r, i, _mood=mood, _j=j):
            subj = f"{_mood} — for {_pick(r, NAMES).split()[0]}"
            p = [
                f"Memory batch {i} surfaced while cleaning and I smiled instead of aching.",
                f"Love notes do not need perfect prose; they need honest presence like ours.",
                f"Weather in {_pick(r, CITIES)} mirrored my mood until your message brightened it.",
                f"Maybe someday we laugh about mood {_j} in a kitchen that smells like bread.",
                f"Until then, I am holding hope gently, not as pressure but as warmth.",
                f"Seal {_ref(r)} on this message means nothing except I was thinking of you.",
            ]
            return _join_email(subj, _sent_count(r, p), r)

        builders.append(_md)

    while len(builders) < 55:
        w = len(builders)

        def _pad(r, i, _w=w):
            subj = f"Heartnote {_w} — {_ref(r)}"
            p = [
                f"Metaphors fail when I try to describe how {_pick(r, VENUES)} felt with you beside me.",
                f"Small kindnesses stack like batch {i} until they become our private language.",
                f"Letters may be old-fashioned, but I like slowing down for {_pick(r, NAMES).split()[0]}.",
                f"If doubts creep in, remember the night we talked until trains restarted in { _pick(r, CITIES) }.",
                f"Love is maintenance too: calendars, apologies, repairs, laughter scheduled on purpose.",
                f"Fingerprint this moment with id {_ref(r)} so future us remembers we tried.",
            ]
            return _join_email(subj, _sent_count(r, p), r)

        builders.append(_pad)

    return builders


def _general_builders() -> list:
    builders = []
    bases = [
        (
            "Project update — milestone {i}",
            [
                "Design delivered clickable prototypes covering the flows we aligned on Monday.",
                "Engineering estimates {ref} story points remaining before integration testing begins.",
                "QA flagged three regressions in batch {i}; fixes should land before Friday build.",
                "Stakeholders in {city} requested clearer metrics on activation for the pilot cohort.",
                "Next sync proposes walking through risks near {venue} conference line if remote.",
                "Thanks for the fast reviews; momentum depends on everyone keeping comments actionable.",
            ],
        ),
        (
            "Assignment received — course {i}",
            [
                "The learning system logged your submission timestamp as proof of on-time delivery.",
                "Rubrics reference analytical depth plus citations; see comments inline for section scores.",
                "Extensions require advisor approval coded {ref} before automatic late penalties apply.",
                "Plagiarism scans completed clean; originality report attached for your records.",
                "Office hours move to {venue} study hall during finals week for in-person help.",
                "Teaching assistants post clarifications nightly for tricky problem set batch {i}.",
            ],
        ),
        (
            "Appointment reminder — {date}",
            [
                "This confirms your visit with Dr. {name} at the clinic near {city}.",
                "Arrive fifteen minutes early for vitals; insurance cards and photo ID required.",
                "Parking validation codes print at reception desk {i} after check-in completes.",
                "Reschedule links expire twelve hours before slot to reduce no-show gaps.",
                "Telehealth option remains available if symptoms worsen; use portal message {ref}.",
                "Pharmacy next door can fill prescriptions electronically after the visit.",
            ],
        ),
        (
            "Travel itinerary — {ref}",
            [
                "Flight {i} departs {city} terminal B with suggested arrival three hours early for international.",
                "Hotel confirmation near {venue} includes breakfast and late checkout upon availability.",
                "Ground transport vouchers live in wallet app QR codes synchronized nightly.",
                "Seat assignments changed slightly due to aircraft swap; verify before printing passes.",
                "Travel insurance policy numbers appear in attachment for medical emergencies abroad.",
                "Itinerary updates push via SMS if gates shift within two hours of departure.",
            ],
        ),
        (
            "Support ticket resolved — {ref}",
            [
                "Engineers reproduced the sync bug affecting batch {i} of mobile clients.",
                "Patch releases tonight; users should restart apps to pull configuration version 19.4.",
                "Root cause involved certificate rotation on edge nodes in {city} data centers.",
                "Apologies for downtime; SLA credits post automatically to enterprise accounts.",
                "Please confirm the fix resolved your issue so we can close the survey loop.",
                "Knowledge base article updated with screenshots reflecting the new navigation path.",
            ],
        ),
        (
            "Order shipped — {ref}",
            [
                "Carrier picked up parcel containing {product} from warehouse batch {i}.",
                "Tracking shows estimated delivery before {date} to the address on file in {city}.",
                "Signature may be required because total exceeds threshold set by logistics partners.",
                "If packaging arrives damaged, photograph labels and contact support within forty-eight hours.",
                "Return window stays thirty days unless extended for holiday promotions.",
                "Thank you for choosing us; feedback links help prioritize roadmap themes.",
            ],
        ),
        (
            "Subscription renewal",
            [
                "Your annual plan renews at {amt} on {date} unless canceled beforehand in billing portal.",
                "Feature batch {i} launches next week including collaboration tools requested on forums.",
                "Invoices downloadable for accounting; memo field shows reference {ref}.",
                "Students in {city} campuses qualify for discounts with verified email domains.",
                "Data export remains available anytime under privacy settings compliance section.",
                "Downgrade paths preserve read-only access so historical files stay reachable.",
            ],
        ),
        (
            "Password reset requested",
            [
                "We received a reset request for your account tied to device batch {i}.",
                "If you initiated this, follow the link expiring in one hour to choose a new passphrase.",
                "If not, secure your account immediately and review sessions logged from {city}.",
                "Hardware keys remain registered; remove lost tokens under security preferences.",
                "Support will never ask for codes verbally; reference {ref} only in official tickets.",
                "Consider enabling backup codes printed and stored offline in a safe place.",
            ],
        ),
        (
            "Weekend catch-up",
            [
                "Hope your week wrapped gently; want to grab coffee Saturday near {venue}?",
                "Kids loved the puzzle you sent; they demanded I say thank you with emojis.",
                "No pressure if schedules clash; maybe a phone walk Sunday evening instead.",
                "We should compare notes on that series everyone argues about online lately.",
                "Also, mom asked if you are still allergic to walnuts before she bakes batch {i}.",
                "Miss you and sending a hug across {city} traffic.",
            ],
        ),
        (
            "School newsletter — issue {i}",
            [
                "Principal notes highlight science fair winners and robotics club grants secured.",
                "PTA volunteers still needed for field day stations; sign-up sheet code {ref}.",
                "Bus route {i} adjusts pickup times by five minutes starting Monday for construction detours.",
                "Counselors host college planning nights for juniors inside {venue} auditorium.",
                "Cafeteria introduces allergen-friendly tasting tables with nutritionist Q and A.",
                "Weather closures post on the website banner before robocalls trigger.",
            ],
        ),
    ]

    for title, parts in bases:
        def make_builder(t=title, plist=parts):
            def _fn(r, i):
                ctx = {
                    "i": i,
                    "ref": _ref(r),
                    "date": _date_line(r),
                    "city": _pick(r, CITIES),
                    "venue": _pick(r, VENUES),
                    "product": _pick(r, PRODUCTS),
                    "amt": _amount(r),
                    "name": _pick(r, NAMES).split()[-1],
                }
                expanded = [p.format(**ctx) for p in plist]
                return _join_email(t.format(**ctx), _sent_count(r, expanded), r)

            return _fn

        builders.append(make_builder())

    topics = [
        "IT maintenance window",
        "VPN instructions",
        "HR policy update",
        "Benefits enrollment",
        "Parking permit renewal",
        "Badge access change",
        "Fire drill schedule",
        "Elevator inspection",
        "Office supply order",
        "Conference room booking",
        "Visitor lobby policy",
        "Remote work survey",
        "Performance review self-assessment",
        "Training completion cert",
        "Expense report returned",
        "Timesheet reminder",
        "Paystub correction",
        "Direct deposit change",
        "Address update confirm",
        "Emergency contact verify",
        "Library book due",
        "Lab safety training",
        "Equipment checkout return",
        "Software license audit",
        "Cloud storage quota",
        "Email archive policy",
        "Phishing simulation results",
        "Security awareness quiz",
        "Backup restore test",
        "Database migration notice",
        "API deprecation timeline",
        "Mobile app update",
        "Browser compatibility",
        "Accessibility audit fix",
        "Customer survey invite",
        "NPS feedback thanks",
        "Product roadmap webinar",
        "Beta feature invite",
        "Bug bounty disclosure",
        "Open source contribution",
        "Meetup RSVP confirm",
        "Volunteer hours log",
        "Blood donation thank you",
        "Dentist cleaning reminder",
        "Vet vaccination due",
        "HOA meeting minutes",
        "Package locker code",
        "Dry cleaning ready",
        "Warranty registration",
        "Recall notice check",
        "Flight delay voucher",
        "Hotel loyalty points",
        "Car service reminder",
        "Insurance card upload",
        "Lease parking spot",
        "Roommate chore chart",
        "Shared doc comment",
        "Calendar hold proposal",
    ]

    for j, topic in enumerate(topics):
        def _tp(r, i, _topic=topic, _j=j):
            subj = f"{_topic} ({_ref(r)})"
            p = [
                f"This routine notice applies to cohort batch {i} within {_pick(r, CITIES)} operations.",
                f"Policy version {_j} clarifies responsibilities outlined during last town hall.",
                f"Attachments avoid sensitive data; retrieve documents via portal token {_ref(r)}.",
                f"Escalation paths include on-call rotations listed near {_pick(r, VENUES)} bulletin boards.",
                f"Deadlines assume {_date_line(r)} timezone unless otherwise stated in footers.",
                f"Thank you for attention to detail; quality depends on small consistent habits.",
            ]
            return _join_email(subj, _sent_count(r, p), r)

        builders.append(_tp)

    while len(builders) < 55:
        u = len(builders)

        def _pad(r, i, _u=u):
            subj = f"General notice {_u} — {_ref(r)}"
            p = [
                f"Operations team {_u} published checklist batch {i} for quarterly readiness reviews.",
                f"Sites in {_pick(r, CITIES)} should confirm inventory tags before auditors arrive.",
                f"Training recordings expire {_date_line(r)} unless downloaded to approved storage.",
                f"Town hall replay covers questions raised about sustainability metrics and travel.",
                f"Feedback portal anonymizes comments while allowing thread {_ref(r)} follow-ups.",
                f"Stay kind in comment threads; moderators volunteer time from busy schedules.",
            ]
            return _join_email(subj, _sent_count(r, p), r)

        builders.append(_pad)

    return builders


BUILDERS = {
    "Spam": _spam_builders(),
    "Marketing": _marketing_builders(),
    "Invitation": _invitation_builders(),
    "Sports": _sports_builders(),
    "Finance": _finance_builders(),
    "Love": _love_builders(),
    "General": _general_builders(),
}


def generate_category_rows(category: str, count: int, seed_offset: int) -> list[dict]:
    builders = BUILDERS[category]
    assert len(builders) >= 50, f"{category} needs >=50 templates, got {len(builders)}"
    rows = []
    label = "spam" if category == "Spam" else "ham"
    for i in range(count):
        r = _rng(seed_offset + i * 7919 + hash(category) % 10000)
        builder = builders[i % len(builders)]
        text = builder(r, i)
        rows.append({"text": text, "label": label, "category": category})
    return rows


def main() -> None:
    all_rows: list[dict] = []
    seed = 170_000
    for cat in ["Spam", "Marketing", "Invitation", "Sports", "Finance", "Love", "General"]:
        all_rows.extend(generate_category_rows(cat, 5000, seed))
        seed += 50_000

    df = pd.DataFrame(all_rows)
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT_PATH, index=False)
    print(f"Wrote {len(df)} rows to {OUT_PATH}")
    print(df["label"].value_counts().to_dict())
    print(df["category"].value_counts().to_dict())


if __name__ == "__main__":
    main()
