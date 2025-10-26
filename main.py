import os
from datetime import datetime, timedelta, timezone
from typing import Optional, List, Dict
import jwt
from fastapi import FastAPI, HTTPException, Depends, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from passlib.context import CryptContext
from pydantic import BaseModel
from dotenv import load_dotenv
import google.generativeai as genai

# Load environment variables
load_dotenv()

# Initialize FastAPI
app = FastAPI(title="Indian Law AI Chatbot")
templates = Jinja2Templates(directory="templates")

# Security
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()
JWT_SECRET = os.getenv("JWT_SECRET", "your-secret-key-change-in-production")
JWT_ALGORITHM = "HS256"

# Demo credentials
DEMO_USERNAME = os.getenv("DEMO_USERNAME", "admin")
DEMO_PASSWORD = os.getenv("DEMO_PASSWORD", "lawai123")

# Configure Gemini
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)
    # Using Gemini 2.0 Flash (latest and fastest)
    model = genai.GenerativeModel('gemini-2.0-flash-exp')
else:
    model = None

# Simple in-memory law database
LAW_DATABASE = [
    {
        "id": "ipc_378",
        "text": "Section 378 IPC - Theft: Whoever, intending to take dishonestly any movable property out of the possession of any person without that person's consent, moves that property in order to such taking, is said to commit theft.",
        "metadata": {"section": "378", "act": "IPC", "topic": "Theft"},
        "keywords": ["theft", "steal", "stealing", "movable property", "dishonest", "378"]
    },
    {
        "id": "ipc_379",
        "text": "Section 379 IPC - Punishment for theft: Whoever commits theft shall be punished with imprisonment of either description for a term which may extend to three years, or with fine, or with both.",
        "metadata": {"section": "379", "act": "IPC", "topic": "Theft"},
        "keywords": ["theft", "punishment", "three years", "imprisonment", "fine", "379"]
    },
    {
        "id": "ipc_302",
        "text": "Section 302 IPC - Punishment for murder: Whoever commits murder shall be punished with death, or imprisonment for life, and shall also be liable to fine.",
        "metadata": {"section": "302", "act": "IPC", "topic": "Murder"},
        "keywords": ["murder", "death", "life imprisonment", "kill", "killing", "302"]
    },
    {
        "id": "ipc_420",
        "text": "Section 420 IPC - Cheating and dishonestly inducing delivery of property: Whoever cheats and thereby dishonestly induces the person deceived to deliver any property to any person, shall be punished with imprisonment which may extend to seven years, and shall also be liable to fine.",
        "metadata": {"section": "420", "act": "IPC", "topic": "Cheating"},
        "keywords": ["cheat", "cheating", "fraud", "dishonest", "deceive", "property", "420", "seven years"]
    },
    {
        "id": "crpc_436",
        "text": "Section 436 CrPC - In what cases bail to be taken: When any person other than a person accused of a non-bailable offence is arrested or detained without warrant, or released on bail, or is arrested or detained, such person shall be released on bail.",
        "metadata": {"section": "436", "act": "CrPC", "topic": "Bail"},
        "keywords": ["bail", "bailable", "arrest", "detained", "warrant", "436", "crpc"]
    },
    {
        "id": "ipc_376",
        "text": "Section 376 IPC - Punishment for rape: Whoever commits rape shall be punished with rigorous imprisonment for a term which shall not be less than ten years, but which may extend to imprisonment for life, and shall also be liable to fine.",
        "metadata": {"section": "376", "act": "IPC", "topic": "Rape"},
        "keywords": ["rape", "sexual assault", "376", "ten years", "life imprisonment"]
    },
    {
        "id": "ipc_498a",
        "text": "Section 498A IPC - Husband or relative of husband of a woman subjecting her to cruelty: Whoever, being the husband or the relative of the husband of a woman, subjects such woman to cruelty shall be punished with imprisonment for a term which may extend to three years and shall also be liable to fine.",
        "metadata": {"section": "498A", "act": "IPC", "topic": "Cruelty"},
        "keywords": ["498a", "cruelty", "husband", "domestic violence", "dowry", "harassment"]
    },
    {
        "id": "const_14",
        "text": "Article 14 Constitution - Equality before law: The State shall not deny to any person equality before the law or the equal protection of the laws within the territory of India.",
        "metadata": {"section": "14", "act": "Constitution", "topic": "Equality"},
        "keywords": ["equality", "equal protection", "article 14", "fundamental rights", "discrimination", "equal before law"]
    },
    {
        "id": "const_15",
        "text": "Article 15 Constitution - Prohibition of discrimination: The State shall not discriminate against any citizen on grounds only of religion, race, caste, sex, place of birth or any of them.",
        "metadata": {"section": "15", "act": "Constitution", "topic": "Anti-Discrimination"},
        "keywords": ["discrimination", "caste", "religion", "sex", "race", "article 15", "prohibition", "fundamental rights", "women", "equality"]
    },
    {
        "id": "const_16",
        "text": "Article 16 Constitution - Equality of opportunity in matters of public employment: There shall be equality of opportunity for all citizens in matters relating to employment or appointment to any office under the State. No citizen shall, on grounds only of religion, race, caste, sex, descent, place of birth, residence or any of them, be ineligible for, or discriminated against in respect of, any employment or office under the State.",
        "metadata": {"section": "16", "act": "Constitution", "topic": "Employment Equality"},
        "keywords": ["article 16", "equality", "employment", "public employment", "job", "government job", "reservation", "fundamental rights", "discrimination"]
    },
    {
        "id": "const_17",
        "text": "Article 17 Constitution - Abolition of Untouchability: Untouchability is abolished and its practice in any form is forbidden. The enforcement of any disability arising out of Untouchability shall be an offence punishable in accordance with law.",
        "metadata": {"section": "17", "act": "Constitution", "topic": "Untouchability"},
        "keywords": ["untouchability", "caste", "abolition", "article 17", "fundamental rights", "social justice", "discrimination"]
    },
    {
        "id": "const_21",
        "text": "Article 21 Constitution - Protection of life and personal liberty: No person shall be deprived of his life or personal liberty except according to procedure established by law.",
        "metadata": {"section": "21", "act": "Constitution", "topic": "Right to Life"},
        "keywords": ["life", "liberty", "article 21", "fundamental rights", "personal freedom", "human rights", "dignity"]
    },
    {
        "id": "const_23",
        "text": "Article 23 Constitution - Prohibition of traffic in human beings and forced labour: Traffic in human beings and begar and other similar forms of forced labour are prohibited and any contravention of this provision shall be an offence punishable in accordance with law.",
        "metadata": {"section": "23", "act": "Constitution", "topic": "Human Trafficking"},
        "keywords": ["slavery", "forced labour", "human trafficking", "article 23", "bonded labour", "exploitation", "fundamental rights"]
    },
    {
        "id": "const_24",
        "text": "Article 24 Constitution - Prohibition of employment of children in factories: No child below the age of fourteen years shall be employed to work in any factory or mine or engaged in any other hazardous employment.",
        "metadata": {"section": "24", "act": "Constitution", "topic": "Child Labour"},
        "keywords": ["child labour", "children", "employment", "article 24", "fundamental rights", "child protection", "factory", "mine"]
    },
    {
        "id": "pocso_4",
        "text": "POCSO Act Section 4 - Punishment for penetrative sexual assault: Whoever commits penetrative sexual assault shall be punished with imprisonment of either description for a term which shall not be less than ten years but which may extend to imprisonment for life, and shall also be liable to fine.",
        "metadata": {"section": "4", "act": "POCSO", "topic": "Child Protection"},
        "keywords": ["pocso", "child abuse", "sexual assault", "children", "minor", "protection", "child sexual abuse"]
    },
    {
        "id": "sc_st_3",
        "text": "SC/ST (Prevention of Atrocities) Act Section 3 - Atrocities against SC/ST: Whoever commits any of the offences listed including insulting or intimidating with intent to humiliate a member of a Scheduled Caste or Scheduled Tribe shall be punishable with imprisonment for a term which shall not be less than six months but which may extend to five years and with fine.",
        "metadata": {"section": "3", "act": "SC/ST Act", "topic": "Caste Atrocities"},
        "keywords": ["sc st act", "scheduled caste", "scheduled tribe", "dalit", "atrocities", "caste discrimination", "untouchability", "social justice"]
    },
    {
        "id": "ipc_375",
        "text": "Section 375 IPC - Definition of Rape: A man is said to commit rape if he has sexual intercourse with a woman under circumstances falling under any of the following descriptions: Against her will, Without her consent, With her consent when obtained by putting her in fear of death or hurt, etc.",
        "metadata": {"section": "375", "act": "IPC", "topic": "Rape"},
        "keywords": ["rape", "sexual assault", "375", "consent", "women protection", "sexual violence"]
    },
    {
        "id": "ipc_370",
        "text": "Section 370 IPC - Trafficking of person: Whoever recruits, transports, harbours, transfers or receives a person by using threats, force, coercion, abduction, fraud, deception or abuse of power for the purpose of exploitation shall be punished with rigorous imprisonment for a term which shall not be less than seven years but which may extend to ten years and shall also be liable to fine.",
        "metadata": {"section": "370", "act": "IPC", "topic": "Human Trafficking"},
        "keywords": ["trafficking", "human trafficking", "slavery", "exploitation", "370", "forced labour", "bonded labour"]
    },
    {
        "id": "dowry_4",
        "text": "Dowry Prohibition Act Section 4 - Penalty for demanding dowry: If any person demands, directly or indirectly, from the parents or guardian of a bride or bridegroom any dowry, he shall be punishable with imprisonment for a term which shall not be less than six months, but which may extend to two years and with fine.",
        "metadata": {"section": "4", "act": "Dowry Act", "topic": "Dowry"},
        "keywords": ["dowry", "marriage", "women protection", "dowry prohibition", "bride", "harassment", "demand"]
    },
    {
        "id": "const_1",
        "text": "Article 1 Constitution - Name and Territory of the Union: India, that is Bharat, shall be a Union of States. The territory of India comprises the territories of the States and Union territories.",
        "metadata": {"section": "1", "act": "Constitution", "topic": "Union and Territory"},
        "keywords": ["article 1", "india", "bharat", "union", "territory", "states", "name"]
    },
    {
        "id": "const_3",
        "text": "Article 3 Constitution - Formation of new States and alteration of areas, boundaries or names of existing States: Parliament may by law form a new State by separation of territory from any State or by uniting two or more States or parts of States or by uniting any territory to a part of any State.",
        "metadata": {"section": "3", "act": "Constitution", "topic": "State Formation"},
        "keywords": ["article 3", "new states", "boundary", "state formation", "territory", "parliament"]
    },
    {
        "id": "const_5",
        "text": "Article 5 Constitution - Citizenship at the commencement of the Constitution: At the commencement of this Constitution, every person who has his domicile in the territory of India shall be deemed to be a citizen of India.",
        "metadata": {"section": "5", "act": "Constitution", "topic": "Citizenship"},
        "keywords": ["article 5", "citizenship", "domicile", "citizen of india", "commencement"]
    },
    {
        "id": "const_19",
        "text": "Article 19 Constitution - Protection of certain rights regarding freedom of speech: All citizens shall have the right to freedom of speech and expression, to assemble peaceably and without arms, to form associations or unions, to move freely throughout the territory of India, to reside and settle in any part of the territory of India, and to practice any profession.",
        "metadata": {"section": "19", "act": "Constitution", "topic": "Six Freedoms"},
        "keywords": ["article 19", "freedom of speech", "expression", "assembly", "association", "movement", "profession", "six freedoms", "fundamental rights"]
    },
    {
        "id": "const_21a",
        "text": "Article 21A Constitution - Right to Education: The State shall provide free and compulsory education to all children of the age of six to fourteen years in such manner as the State may, by law, determine.",
        "metadata": {"section": "21A", "act": "Constitution", "topic": "Right to Education"},
        "keywords": ["article 21a", "education", "right to education", "free education", "children", "compulsory education", "rte"]
    },
    {
        "id": "const_32",
        "text": "Article 32 Constitution - Remedies for enforcement of rights: The right to move the Supreme Court by appropriate proceedings for the enforcement of the rights conferred by this Part is guaranteed. The Supreme Court shall have power to issue directions or orders or writs for the enforcement of any of the rights conferred by this Part.",
        "metadata": {"section": "32", "act": "Constitution", "topic": "Constitutional Remedies"},
        "keywords": ["article 32", "constitutional remedies", "supreme court", "writs", "fundamental rights", "heart and soul", "enforcement"]
    },
    {
        "id": "const_39a",
        "text": "Article 39A Constitution - Equal justice and free legal aid: The State shall secure that the operation of the legal system promotes justice, on a basis of equal opportunity, and shall, in particular, provide free legal aid by suitable legislation or schemes to ensure that opportunities for securing justice are not denied to any citizen by reason of economic or other disabilities.",
        "metadata": {"section": "39A", "act": "Constitution", "topic": "Legal Aid"},
        "keywords": ["article 39a", "legal aid", "free legal aid", "justice", "equal justice", "poor", "directive principles", "legal assistance"]
    },
    {
        "id": "const_40",
        "text": "Article 40 Constitution - Organisation of village panchayats: The State shall take steps to organise village panchayats and endow them with such powers and authority as may be necessary to enable them to function as units of self-government.",
        "metadata": {"section": "40", "act": "Constitution", "topic": "Panchayats"},
        "keywords": ["article 40", "panchayat", "village", "local government", "self government", "directive principles"]
    },
    {
        "id": "const_44",
        "text": "Article 44 Constitution - Uniform Civil Code: The State shall endeavour to secure for the citizens a uniform civil code throughout the territory of India.",
        "metadata": {"section": "44", "act": "Constitution", "topic": "Uniform Civil Code"},
        "keywords": ["article 44", "uniform civil code", "ucc", "civil code", "directive principles", "personal laws"]
    },
    {
        "id": "const_50",
        "text": "Article 50 Constitution - Separation of judiciary from executive: The State shall take steps to separate the judiciary from the executive in the public services of the State.",
        "metadata": {"section": "50", "act": "Constitution", "topic": "Separation of Powers"},
        "keywords": ["article 50", "separation of powers", "judiciary", "executive", "independence", "directive principles"]
    },
    {
        "id": "const_51",
        "text": "Article 51 Constitution - Promotion of international peace and security: The State shall endeavour to promote international peace and security, maintain just and honourable relations between nations, foster respect for international law and treaty obligations, and encourage settlement of international disputes by arbitration.",
        "metadata": {"section": "51", "act": "Constitution", "topic": "International Peace"},
        "keywords": ["article 51", "international peace", "foreign policy", "international law", "treaty", "arbitration", "directive principles", "peace"]
    },
    {
        "id": "const_51a",
        "text": "Article 51A Constitution - Fundamental Duties: It shall be the duty of every citizen of India to abide by the Constitution, respect the national flag and anthem, cherish the ideals of the freedom struggle, protect the sovereignty and integrity of India, defend the country, promote harmony, preserve composite culture, protect the environment, develop scientific temper, safeguard public property, and strive towards excellence.",
        "metadata": {"section": "51A", "act": "Constitution", "topic": "Fundamental Duties"},
        "keywords": ["article 51a", "fundamental duties", "duties", "citizen duties", "national flag", "anthem", "environment", "scientific temper"]
    },
    {
        "id": "const_52",
        "text": "Article 52 Constitution - The President of India: There shall be a President of India.",
        "metadata": {"section": "52", "act": "Constitution", "topic": "President"},
        "keywords": ["article 52", "president", "president of india", "head of state", "union"]
    },
    {
        "id": "const_61",
        "text": "Article 61 Constitution - Procedure for impeachment of the President: When a President is to be impeached for violation of the Constitution, the charge shall be preferred by either House of Parliament. The charge shall be investigated by the other House and if sustained by not less than two-thirds of the total membership, the President shall stand removed from office.",
        "metadata": {"section": "61", "act": "Constitution", "topic": "Impeachment"},
        "keywords": ["article 61", "impeachment", "president impeachment", "removal", "parliament", "two thirds"]
    },
    {
        "id": "const_72",
        "text": "Article 72 Constitution - Power of President to grant pardons: The President shall have the power to grant pardons, reprieves, respites or remissions of punishment or to suspend, remit or commute the sentence of any person convicted of any offence.",
        "metadata": {"section": "72", "act": "Constitution", "topic": "Pardoning Power"},
        "keywords": ["article 72", "pardon", "pardoning power", "president", "mercy petition", "commute", "death sentence"]
    },
    {
        "id": "const_74",
        "text": "Article 74 Constitution - Council of Ministers to aid and advise President: There shall be a Council of Ministers with the Prime Minister at the head to aid and advise the President who shall, in the exercise of his functions, act in accordance with such advice.",
        "metadata": {"section": "74", "act": "Constitution", "topic": "Council of Ministers"},
        "keywords": ["article 74", "council of ministers", "prime minister", "cabinet", "advice", "president"]
    },
    {
        "id": "const_76",
        "text": "Article 76 Constitution - Attorney-General for India: The President shall appoint a person who is qualified to be appointed a Judge of the Supreme Court to be Attorney-General for India. It shall be the duty of the Attorney-General to give advice to the Government of India upon such legal matters and to perform such other duties of a legal character.",
        "metadata": {"section": "76", "act": "Constitution", "topic": "Attorney General"},
        "keywords": ["article 76", "attorney general", "law officer", "legal advisor", "government", "supreme court"]
    },
    {
        "id": "const_108",
        "text": "Article 108 Constitution - Joint sitting of both Houses in certain cases: If after a Bill has been passed by one House and rejected by the other House, or if the Bill is not passed by the other House within six months, the President may summon the Houses to meet in a joint sitting for the purpose of deliberating and voting on the Bill.",
        "metadata": {"section": "108", "act": "Constitution", "topic": "Joint Session"},
        "keywords": ["article 108", "joint sitting", "parliament", "lok sabha", "rajya sabha", "deadlock", "bill"]
    },
    {
        "id": "const_110",
        "text": "Article 110 Constitution - Definition of Money Bills: A Bill shall be deemed to be a Money Bill if it contains only provisions dealing with the imposition, abolition, remission, alteration or regulation of any tax, or the regulation of the borrowing of money by the Government of India.",
        "metadata": {"section": "110", "act": "Constitution", "topic": "Money Bill"},
        "keywords": ["article 110", "money bill", "finance bill", "tax", "lok sabha", "budget", "financial"]
    },
    {
        "id": "const_112",
        "text": "Article 112 Constitution - Annual Financial Statement (Budget): The President shall in respect of every financial year cause to be laid before both the Houses of Parliament a statement of the estimated receipts and expenditure of the Government of India for that year, referred to as the 'annual financial statement' or Budget.",
        "metadata": {"section": "112", "act": "Constitution", "topic": "Budget"},
        "keywords": ["article 112", "budget", "annual financial statement", "union budget", "parliament", "finance"]
    },
    {
        "id": "const_123",
        "text": "Article 123 Constitution - Power of President to promulgate Ordinances: If the President is satisfied that circumstances exist which render it necessary for him to take immediate action, he may promulgate such Ordinances as the circumstances appear to him to require. Such Ordinance shall have the same force and effect as an Act of Parliament.",
        "metadata": {"section": "123", "act": "Constitution", "topic": "Ordinances"},
        "keywords": ["article 123", "ordinance", "president ordinance", "emergency legislation", "parliament", "immediate action"]
    },
    {
        "id": "const_124",
        "text": "Article 124 Constitution - Establishment and constitution of Supreme Court: There shall be a Supreme Court of India consisting of a Chief Justice of India and, until Parliament by law prescribes a larger number, of not more than thirty-one other Judges.",
        "metadata": {"section": "124", "act": "Constitution", "topic": "Supreme Court"},
        "keywords": ["article 124", "supreme court", "chief justice", "judges", "judiciary", "apex court"]
    },
    {
        "id": "const_148",
        "text": "Article 148 Constitution - Comptroller and Auditor-General of India (CAG): There shall be a Comptroller and Auditor-General of India who shall be appointed by the President and shall only be removed in like manner and on the like grounds as a Judge of the Supreme Court. The CAG shall audit all expenditure from the Consolidated Fund of India.",
        "metadata": {"section": "148", "act": "Constitution", "topic": "CAG"},
        "keywords": ["article 148", "cag", "comptroller", "auditor general", "audit", "public accounts", "financial"]
    },
    {
        "id": "const_153",
        "text": "Article 153 Constitution - Governors of States: There shall be a Governor for each State. One person may be appointed as Governor for two or more States.",
        "metadata": {"section": "153", "act": "Constitution", "topic": "Governor"},
        "keywords": ["article 153", "governor", "state", "head of state", "appointment"]
    },
    {
        "id": "const_161",
        "text": "Article 161 Constitution - Power of Governor to grant pardons: The Governor of a State shall have the power to grant pardons, reprieves, respites or remissions of punishment or to suspend, remit or commute the sentence of any person convicted of any offence against any law relating to a matter to which the executive power of the State extends.",
        "metadata": {"section": "161", "act": "Constitution", "topic": "Governor's Pardon"},
        "keywords": ["article 161", "governor", "pardon", "mercy petition", "state", "commute"]
    },
    {
        "id": "const_213",
        "text": "Article 213 Constitution - Power of Governor to promulgate Ordinances: If at any time the Legislature of the State is not in session, the Governor may promulgate such Ordinances as the circumstances appear to him to require. Such Ordinance shall have the same force and effect as an Act of the Legislature of the State.",
        "metadata": {"section": "213", "act": "Constitution", "topic": "State Ordinances"},
        "keywords": ["article 213", "ordinance", "governor ordinance", "state legislature", "emergency legislation"]
    },
    {
        "id": "const_214",
        "text": "Article 214 Constitution - High Courts for States: There shall be a High Court for each State.",
        "metadata": {"section": "214", "act": "Constitution", "topic": "High Court"},
        "keywords": ["article 214", "high court", "state", "judiciary", "court"]
    },
    {
        "id": "const_226",
        "text": "Article 226 Constitution - Power of High Courts to issue writs: Every High Court shall have power to issue to any person or authority, including in appropriate cases, any Government, within its territorial jurisdiction directions, orders or writs, including writs in the nature of habeas corpus, mandamus, prohibition, quo warranto and certiorari for the enforcement of any fundamental rights and for any other purpose.",
        "metadata": {"section": "226", "act": "Constitution", "topic": "Writs"},
        "keywords": ["article 226", "writs", "high court", "habeas corpus", "mandamus", "certiorari", "fundamental rights", "judicial review"]
    },
    {
        "id": "const_243b",
        "text": "Article 243B Constitution - Constitution of Panchayats: There shall be constituted in every State, Panchayats at the village, intermediate and district levels in accordance with the provisions of this Part.",
        "metadata": {"section": "243B", "act": "Constitution", "topic": "Panchayati Raj"},
        "keywords": ["article 243b", "panchayat", "local government", "village", "gram sabha", "73rd amendment"]
    },
    {
        "id": "const_243p",
        "text": "Article 243P Constitution - Definition of Municipalities: For the purposes of this Part, a Municipality may be a Nagar Panchayat (a transitional area), a Municipal Council for a smaller urban area, or a Municipal Corporation for a larger urban area.",
        "metadata": {"section": "243P", "act": "Constitution", "topic": "Municipalities"},
        "keywords": ["article 243p", "municipality", "municipal corporation", "urban", "local government", "74th amendment"]
    },
    {
        "id": "const_265",
        "text": "Article 265 Constitution - Taxes not to be imposed save by authority of law: No tax shall be levied or collected except by authority of law.",
        "metadata": {"section": "265", "act": "Constitution", "topic": "Taxation"},
        "keywords": ["article 265", "tax", "taxation", "levy", "law", "authority"]
    },
    {
        "id": "const_300a",
        "text": "Article 300A Constitution - Right to Property: No person shall be deprived of his property save by authority of law. (Note: Right to property was removed from Fundamental Rights by 44th Amendment and made a legal/constitutional right)",
        "metadata": {"section": "300A", "act": "Constitution", "topic": "Property Rights"},
        "keywords": ["article 300a", "property", "right to property", "legal right", "44th amendment", "land"]
    },
    {
        "id": "const_312",
        "text": "Article 312 Constitution - All-India Services: If the Rajya Sabha declares by resolution that it is necessary in the national interest to create one or more All-India Services, Parliament may by law provide for the creation of those services. Currently includes IAS, IPS, and IFS.",
        "metadata": {"section": "312", "act": "Constitution", "topic": "Civil Services"},
        "keywords": ["article 312", "all india services", "ias", "ips", "ifs", "civil services", "bureaucracy"]
    },
    {
        "id": "const_324",
        "text": "Article 324 Constitution - Superintendence, direction and control of elections: The superintendence, direction and control of the preparation of the electoral rolls and the conduct of all elections shall be vested in the Election Commission of India. The Election Commission shall consist of the Chief Election Commissioner and such number of other Election Commissioners as the President may fix.",
        "metadata": {"section": "324", "act": "Constitution", "topic": "Election Commission"},
        "keywords": ["article 324", "election commission", "elections", "chief election commissioner", "electoral rolls", "voting"]
    },
    {
        "id": "const_352",
        "text": "Article 352 Constitution - Proclamation of Emergency (National Emergency): If the President is satisfied that a grave emergency exists whereby the security of India or of any part of the territory thereof is threatened by war or external aggression or armed rebellion, he may proclaim a state of emergency. During emergency, fundamental rights can be suspended.",
        "metadata": {"section": "352", "act": "Constitution", "topic": "National Emergency"},
        "keywords": ["article 352", "emergency", "national emergency", "war", "armed rebellion", "president", "fundamental rights"]
    },
    {
        "id": "const_356",
        "text": "Article 356 Constitution - President's Rule: If the President is satisfied that a situation has arisen in which the government of a State cannot be carried on in accordance with the provisions of the Constitution, the President may assume to himself all or any of the functions of the Government of the State and declare that the powers of the Legislature of the State shall be exercisable by Parliament.",
        "metadata": {"section": "356", "act": "Constitution", "topic": "President's Rule"},
        "keywords": ["article 356", "president's rule", "state emergency", "constitutional breakdown", "governor", "state government"]
    },
    {
        "id": "const_360",
        "text": "Article 360 Constitution - Provisions as to Financial Emergency: If the President is satisfied that a situation has arisen whereby the financial stability or credit of India or of any part of the territory thereof is threatened, he may proclaim a financial emergency.",
        "metadata": {"section": "360", "act": "Constitution", "topic": "Financial Emergency"},
        "keywords": ["article 360", "financial emergency", "economic crisis", "president", "financial stability"]
    },
    {
        "id": "const_368",
        "text": "Article 368 Constitution - Power of Parliament to amend the Constitution and procedure therefor: Parliament may amend any provision of this Constitution by way of addition, variation or repeal. An amendment requires a special majority (two-thirds of members present and voting, and majority of total membership). Certain amendments also require ratification by at least half of the State Legislatures.",
        "metadata": {"section": "368", "act": "Constitution", "topic": "Constitutional Amendment"},
        "keywords": ["article 368", "constitutional amendment", "parliament", "special majority", "two thirds", "state ratification", "amendment procedure"]
    }
]

def simple_search(query: str, top_k: int = 3) -> List[Dict]:
    """Simple keyword-based search in law database"""
    query_lower = query.lower()
    query_words = set(query_lower.split())
    
    # Score each law based on keyword matches
    scored_laws = []
    for law in LAW_DATABASE:
        score = 0
        # Check exact keyword matches
        for keyword in law["keywords"]:
            if keyword in query_lower:
                score += 2
        
        # Check word overlap
        law_words = set(" ".join(law["keywords"]).split())
        common_words = query_words.intersection(law_words)
        score += len(common_words)
        
        # Check if query words are in the law text
        for word in query_words:
            if word in law["text"].lower():
                score += 1
        
        if score > 0:
            scored_laws.append((score, law))
    
    # Sort by score and return top k
    scored_laws.sort(key=lambda x: x[0], reverse=True)
    return [law for score, law in scored_laws[:top_k]]

# Pydantic models
class LoginRequest(BaseModel):
    username: str
    password: str

class ChatRequest(BaseModel):
    message: str

class ChatResponse(BaseModel):
    response: str
    sources: list

# Helper functions
def create_jwt_token(username: str) -> str:
    expiration = datetime.now(timezone.utc) + timedelta(hours=24)
    token = jwt.encode(
        {"sub": username, "exp": expiration},
        JWT_SECRET,
        algorithm=JWT_ALGORITHM
    )
    return token

def verify_token(credentials: HTTPAuthorizationCredentials = Depends(security)) -> str:
    try:
        token = credentials.credentials
        payload = jwt.decode(token, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        username = payload.get("sub")
        if username is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return username
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token")

def rag_query(question: str) -> dict:
    """Perform RAG query on Indian laws database"""
    if not model:
        return {
            "response": "⚠️ Gemini API key not configured. Please add your API key to .env file.",
            "sources": []
        }
    
    # Retrieve relevant documents using simple search
    relevant_laws = simple_search(question, top_k=3)
    
    if not relevant_laws:
        return {
            "response": "I couldn't find relevant information in the Indian law database for your query. Please try rephrasing or ask about IPC sections, criminal law, bail, theft, murder, cheating, or related topics.",
            "sources": []
        }
    
    # Prepare context and sources
    context = "\n\n".join([law["text"] for law in relevant_laws])
    sources = [law["metadata"] for law in relevant_laws]
    
    # Generate response with Gemini
    prompt = f"""You are an Indian Law expert assistant. Answer the question based on the following legal sections from Indian law:

{context}

Question: {question}

Instructions:
- Provide accurate information based on the legal sections above
- Cite specific section numbers when applicable
- If the question is not covered by the provided sections, say so
- Be clear and concise

Answer:"""
    
    try:
        response = model.generate_content(prompt)
        return {
            "response": response.text,
            "sources": sources
        }
    except Exception as e:
        return {
            "response": f"Error generating response: {str(e)}",
            "sources": []
        }

# Routes
@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    """Serve the main page"""
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/api/login")
async def login(login_data: LoginRequest):
    """Simple login endpoint"""
    if login_data.username == DEMO_USERNAME and login_data.password == DEMO_PASSWORD:
        token = create_jwt_token(login_data.username)
        return {"token": token, "message": "Login successful"}
    raise HTTPException(status_code=401, detail="Invalid credentials")

@app.post("/api/chat", response_model=ChatResponse)
async def chat(chat_data: ChatRequest, username: str = Depends(verify_token)):
    """Chat endpoint with RAG"""
    result = rag_query(chat_data.message)
    return ChatResponse(**result)

@app.get("/api/health")
async def health():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "gemini_configured": model is not None,
        "laws_indexed": len(LAW_DATABASE)
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5000)

