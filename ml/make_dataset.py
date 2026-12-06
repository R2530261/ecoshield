"""Generate 1,000 SYNTHETIC Zimbabwe SMS (500 REAL, 500 FAKE). No real people, numbers or links."""
import csv, random, re
random.seed(42)

def fill(t):
    v = dict(
        amt=random.choice([f"US${random.randint(2,900)}.00", f"ZiG{random.randint(20,5000)}.00", f"${random.randint(5,800)}"]),
        bal=random.choice([f"US${random.uniform(1,900):.2f}", f"ZiG{random.uniform(5,5000):.2f}"]),
        ref="".join(random.choices("ABCDEFGHJKLMNPQRSTUVWXYZ", k=2)) + f"{random.randint(100000,999999)}.{random.randint(1000,9999)}",
        town=random.choice("Harare Gokwe Chitungwiza Nkayi Bulawayo Mutare Gweru Masvingo Rusape Bindura".split()),
        v=f"Victim {random.randint(1,9)}",
        num=random.choice(["077XXX XXXX","078XXX XXXX"]),
        link=random.choice(["http://ecocash-bonus.example","http://free-data.example/claim","bit.example/10GB","www.econet-promo.example"]),
        day=random.choice(["Muvhuro","Chitatu","Chishanu","Monday","Friday","mangwana","kusasa"]),
        time=f"{random.randint(7,17)}:{random.choice(['00','15','30','45'])}",
        gb=random.choice(["5GB","10GB","20GB","50GB"]))
    return t.format(**v)

# (language, template)
REAL = {
 "real_ecocash": (150, [
  ("en","Confirmed. You have received {amt} from {v} 077XXX XXXX. Ref {ref}. New balance {bal}."),
  ("en","Transfer confirmed: {amt} sent to {v}. Approval code {ref}. Your EcoCash balance is {bal}."),
  ("en","CashIn of {amt} from agent {town} successful. Ref {ref}. Balance {bal}."),
  ("en","You paid {amt} to a merchant in {town}. Txn ID {ref}. Bal {bal}."),
  ("en","CashOut {amt} at {town} agent confirmed. Ref {ref}. New wallet balance {bal}."),
  ("sn","Matambira {amt} kubva kuna {v}. Ref {ref}. Mari yasara {bal}."),
  ("nd","Usuthole {amt} evela ku {v}. Ref {ref}. Imali esele {bal}."),
  ("en","Airtime purchase of {amt} successful. Ref {ref}. EcoCash balance {bal}."),
  ("en","Your one time password is XXXXXX. Do not share it with anyone. EcoCash will never call you for it.")]),
 "real_family": (150, [
  ("sn","Mhoro amai, ndasvika zvakanaka ku{town}. Ndichafona manheru."),
  ("sn","Gogo, mari yechikoro ndatumira. Tarisai balance yenyu."),
  ("sn","Baba, bhazi rasimuka ku{town} na{time}. Musanetseka."),
  ("sn","Ndiri kuuya {day}. Munoda shuga here kana mafuta?"),
  ("sn","Sekuru, mvura yanaya here ku{town}? Tinokukwazisai."),
  ("nd","Salibonani gogo, ngifikile e{town}. Ngizalifonela ntambama."),
  ("nd","Mama, ngiyabuya {day}. Lifuna ngithenge ini e{town}?"),
  ("mix","Hie sisi, send me the school list please, ndiri ku{town} town."),
  ("mix","Mhamha ndapedza exams, see you {day}. Love you."),
  ("sn","Ndapota nditumirewo mari yebhazi {amt} kana mawana mukana, ndichataura nemi pafoni.")]),
 "real_hospital": (60, [
  ("en","{town} Clinic reminder: your review date is {day} at {time}. Bring your card."),
  ("sn","Chipatara che{town}: musakanganwa zuva renyu rekudzoka {day} na{time}."),
  ("nd","Isibhedlela se{town}: libuye ngo{day} ngo{time} lilencwadi yenu.")]),
 "real_school": (60, [
  ("en","{town} Primary: consultation day is {day} at {time}. Parents please attend."),
  ("sn","Vabereki, musangano wechikoro uripo {day} na{time} pa{town} Primary."),
  ("en","Reminder: school fees of {amt} are due {day}. Pay at the school bursar office."),
  ("nd","Bazali, umhlangano wesikolo ngo{day} ngo{time}.")]),
 "real_utility": (80, [
  ("en","ZESA token purchase successful. Amount {amt}. Units {time} kWh. Ref {ref}."),
  ("en","ZESA: planned maintenance in {town} on {day} from {time}. We apologise."),
  ("sn","ZESA: magetsi achadzimwa mu{town} {day} kubva na{time}."),
  ("en","Econet: your {gb} bundle expires on {day}. Dial *143# to buy another."),
  ("en","{town} City Council: water will be off {day} from {time}.")]),
}
FAKE = {
 "free_data": (80, [
  ("en","CONGRATS! Econet is giving you FREE {gb} data. Click {link} now, offer ends today!"),
  ("sn","Makorokoto! Mawana {gb} yemahara kubva kuEconet. Dzvanyai {link} izvozvi."),
  ("nd","Halala! Uzuze {gb} yamahhala. Chofoza {link} masinyane."),
  ("mix","Free {gb} for {town} customers! Ngenai pa {link} then tiudzei OTP.")]),
 "fake_blocked": (80, [
  ("en","URGENT: Your EcoCash is BLOCKED. Send your PIN to {num} to unblock today."),
  ("sn","Account yenyu yeEcoCash yavharwa. Tumirai PIN yenyu ku {num} nekukurumidza."),
  ("nd","I-EcoCash yakho ivaliwe. Thumela i-PIN ku {num} khathesi."),
  ("en","EcoCash alert: wallet suspended. Verify at {link} or lose your money within 1 hour.")]),
 "fake_friend": (80, [
  ("sn","Mhoro ndini {v}, iyi inhamba yangu itsva. Nditumire {amt} nekukurumidza, ndine dambudziko."),
  ("sn","Gogo ndiri muchipatara ku{town}, tumirai {amt} ku {num} izvozvi. Musaudze munhu."),
  ("nd","Gogo yimi inombolo yami entsha. Ngicela {amt} masinyane ku {num}."),
  ("mix","Hi its me {v}, phone yangu yafa. Send {amt} to {num} urgently pls.")]),
 "fake_payment": (80, [
  ("en","You have received {amt} from {v}. Sent by mistake, please reverse to {num} now."),
  ("en","EcoCash: You received {amt}. Call {num} to confirm and release the funds."),
  ("sn","Matambira {amt}. Ndakanganisa, ndapota dzoserai ku {num} izvozvi."),
  ("mix","Confirmed you received {amt} Ref {ref}. Ndatumira by mistake, send back ku {num}."),
  ("en","Confirmed. You have received {amt} from {v}. Ref {ref}. New balance {bal}. Wrong number, kindly return to {num}.")]),
 "fake_loan": (50, [
  ("en","You qualify for an instant EcoCash loan of {amt}. Enter your PIN at {link}"),
  ("sn","Chikwereti che{amt} pasina collateral. Tumirai mari yekunyoresa ku {num} nhasi.")]),
 "fake_job": (50, [
  ("en","Job offer in {town}: earn {amt} weekly. Pay registration fee to {num} today."),
  ("sn","Basa riripo ku{town}. Bhadharai mari yefomu ku {num} nzvimbo dzisati dzapera.")]),
 "sim_swap": (80, [
  ("en","Econet: your SIM will be deactivated today. Reply with the OTP we just sent you."),
  ("sn","SIM card yenyu ichavharwa. Tiudzei code yamatumirwa kuti irambe ichishanda."),
  ("nd","I-SIM yakho izavalwa. Sithumele i-OTP oyitholileyo ku {num}."),
  ("mix","Network upgrade ku{town}: call {num} and give agent your OTP to keep your line.")]),
}
PRE_R = ["", "", "", "Hesi. ", "Info: "]
PRE_F = ["", "", "", "URGENT! ", "Dear customer, ", "Hesi. "]
rows, seen = [], set()
for label, groups, pre in (("REAL", REAL, PRE_R), ("FAKE", FAKE, PRE_F)):
    for kind, (n, temps) in groups.items():
        made = tries = 0
        while made < n:
            tries += 1
            assert tries < 100000, kind
            i = made % len(temps)
            lang, t = temps[i]
            p = random.choice(pre)
            if "ecocash" in kind: p = ""
            s = p + fill(t)
            if tries > 300:  # short templates run out of variations: add natural sign-offs
                s += " " + random.choice(["Thanks.","Maita basa.","Siyabonga.","Ndatenda.","Ngiyabonga.","Mufare.","Regards."])
            if tries > 1500:
                s = random.choice(["Mhoroi. ","Sawubona. ","Good day. ","Makadii. "]) + s
            if s in seen: continue
            seen.add(s); made += 1
            rows.append(dict(sms_text=s, label=label, scam_type=kind if label=="FAKE" else "none",
                             language=lang, source=f"synthetic:{kind}:t{i}"))
random.shuffle(rows)
with open("ecoshield_dataset.csv","w",newline="",encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
print(len(rows), sum(r["label"]=="REAL" for r in rows), "numbered:", sum(r["sms_text"].endswith(")") for r in rows))
