"""CENG468 | Yalnızca ürün düzeyinde önceden hesaplanmış özetler kullanılır."""

from pathlib import Path
import csv, json
import streamlit as st
from collections import defaultdict
from html import escape

KOK = Path(__file__).resolve().parent / "ozet"
st.set_page_config(page_title="Sepet önerileri", page_icon="🛍️", layout="wide")
st.markdown(
    """<style>
.block-container{max-width:1120px;padding-top:3.5rem;padding-bottom:1rem}
.kucuk{font-size:14px;letter-spacing:.08em;color:#862649;font-weight:700}
.bas{font-weight:750;font-size:32px;line-height:1.24;margin:4px 0 8px;color:#43172c}
.kart{border:1px solid #dfd4d7;border-radius:14px;background:#fff;padding:16px 20px}
.ad{font-size:21px;font-weight:750;color:#632042}
.sat{display:flex;min-width:0;align-items:center;border-top:1px solid #ece4e5;gap:12px;margin-top:10px;padding-top:10px}
.sira{background:#f8edf1;color:#662044;font-size:17px;line-height:31px;border-radius:8px;width:32px;text-align:center;font-weight:700}
.deger{margin-left:auto;white-space:nowrap;text-align:right;font-weight:700;color:#086450;font-size:19px}
.detay{font-size:14px;color:#675661;font-weight:400}
.yorum{padding:12px 18px;border-radius:10px;background:#e6f4ee;color:#134e45;font-size:16px}
.ornek{color:#802b50;font-size:13px;font-weight:700;letter-spacing:.02em}
.nokta{display:inline-block;width:15px;height:15px;margin-right:7px;vertical-align:-2px;border-radius:50%;box-shadow:inset 0 0 0 1px #50223324}
.aciklama{font-size:14px;color:#704256;line-height:1.4;padding-top:2px}
.sat .sira{flex-shrink:0}
@media(max-width:600px){.kart{padding:12px}.sat{gap:7px}.deger{font-size:15px}.sat .detay{font-size:12px}.sat .sira{width:22px}.sat b{font-size:14px}}
</style>""",
    unsafe_allow_html=True,
)


def csv_oku(isim):
    with (KOK / (isim + ".csv")).open(encoding="utf-8-sig") as f:
        yield from csv.DictReader(f, delimiter=";")


@st.cache_resource
def getir():
    kat = {r["urun"]: r for r in csv_oku("katalog")}
    dizin = {}
    for a in ["apriori", "kullanici", "oturum"]:
        d = defaultdict(list)
        for r in csv_oku(a):
            d[r["girdi"]].append(r)
        dizin[a] = dict(d)
    return (
        kat,
        {r["urun"]: r for r in csv_oku("urun_etiketleri")},
        dizin,
        json.loads((KOK / "secim.json").read_text(encoding="utf-8"))["secimler"],
        {r["girdi"] + "-" + r["aday"]: r for r in csv_oku("ornek_ciftler")},
    )


def sayi(v, n=0):
    return f"{float(v):,.{n}f}".translate(str.maketrans(",.", ".,"))


def yaz(s):
    st.markdown(s, unsafe_allow_html=True)


def ornek(kod):
    st.session_state["kod"] = kod


kat, etiketler, dizin, sec, cift = getir()
# A–D için yalnızca sunum amaçlı renk örnekleri. Puan hesaplarında kullanılmaz.
RENK = {"A": "#B26070", "B": "#812440", "C": "#EDBCBF", "D": "#B19ACE"}


def marka(x):
    return {"grattol": "Grattol", "benovy": "Benovy", "cnd": "CND", "inm": "INM",
            "runail": "ruNail", "irisk": "Irisk"}.get(kat[x]["marka"], kat[x]["marka"] or "Marka bilinmiyor")


def etiket(x):
    return etiketler.get(x, {})


def ad(x):
    return etiket(x).get("temsili_ad", "") if goster else ""


def gorunum(x):
    ek = etiket(x)
    if ad(x):
        return f"{ad(x)} (temsili) · {marka(x)} · {x}"
    if ek.get("ceviri"):
        return f"{marka(x)} · {x} · Kategori {ek['ceviri']}"
    return f"{marka(x)} · {x}"


def ad_html(x):
    ek = etiket(x)
    if ad(x):
        harf = ek["harf"]
        nokta = f'<span class="nokta" style="background:{RENK[harf]}" aria-hidden="true"></span>'
        return nokta + f'<b>{escape(ad(x))}</b>'
    return f'<b>{escape(marka(x))}</b>'


def alt_yazi(x):
    ek = etiket(x)
    if ad(x):
        return f'<span class="ornek">Temsili</span> · {escape(marka(x))} · {x}'
    tur = ek.get('ceviri', '')
    return x + (f' · {escape(tur)} (kategori)' if tur else '')


def aranan(x):
    return x.strip().casefold().replace('i\u0307','i').replace('ı','i')

alt = sec["Apriori"]["alt"]
gv = sec["Apriori"]["guven_yuzde"]
h = sec["Kullanıcı"]["alt"]
yaz('<div class="kucuk">KOZMETİK MAĞAZASI</div><div class="bas">Size uygun ürünleri keşfedin</div>')
st.write("İlgilendiğiniz ürünü seçin; birlikte tercih edilen ürünleri keşfedin.")
akademik = st.toggle("Akademik analiz ve örnek senaryolar", value=False)
goster = st.toggle("Temsili ürün adlarını göster", value=True)
if "kod" not in st.session_state:
    st.session_state["kod"] = "5809911"
ara = aranan(st.text_input("Ürün ara", placeholder="Marka, kategori, ürün kodu veya örnek ad", key="ara"))
if len(ara) >= 2:
    bulunan = [x for x in kat if ara in aranan(gorunum(x))]
    if bulunan:
        kod2 = st.selectbox("Arama sonuçları", sorted(bulunan, key=lambda x: -int(kat[x]["alici"]))[:100], format_func=gorunum)
        st.button("Bu ürünü seç", on_click=ornek, args=(kod2,))
        st.caption(f"{sayi(len(bulunan))} sonuç; en çok alıcısı olan ilk 100 ürün gösterilir.")
    else:
        st.info("Eşleşme bulunamadı. Başka bir marka veya kod deneyin.")
if not akademik:
    st.caption("Örnek ürünler · Jel oje adları ve renkleri temsilidir, gerçek ürün adı değildir.")
    for c, x in zip(st.columns(4), ['5809911', '5809912', '5809910', '5816170']):
        if x in kat and etiket(x).get("harf"):
            c.button((ad(x) + " (temsili)") if ad(x) else marka(x) + " · " + x, on_click=ornek, args=(x,), use_container_width=True)
else:
    st.caption("Sunum için hazır test senaryoları")
    for c, (isim, x) in zip(st.columns(6), [("A ürünü", "5809911"), ("Eldiven", "5901987"), ("Aynı liste", "5809910"), ("Farklı liste", "5304"), ("Ayrı sepetler", "5586142"), ("Öneri yok", "3929")]):
        c.button(isim, on_click=ornek, args=(x,), use_container_width=True)
    st.text_input("Ürün kodu", key="kod", max_chars=14)
kod = st.session_state["kod"].strip()
if kod not in kat:
    st.warning(
        "Bu ürün kodu eğitim kataloğunda yok. Örneklerden birini seçin veya katalogda arayın."
    )
    st.stop()
r = kat[kod]
ap, cf, ot = [dizin[a].get(kod, []) for a in ("apriori", "kullanici", "oturum")]
gorunen=[kod]+[v["aday"] for v in ap+cf]
notum=""
if any(ad(x) for x in gorunen):
    notum = ('<div class="aciklama">Jel oje ve renk adları sunum için varsayıldı. Marka, ürün kodu ve satın alma sayıları veriden gelir.</div>')
yaz(f'<div>{ad_html(kod)} &nbsp; · &nbsp; {alt_yazi(kod)} &nbsp; | &nbsp; {sayi(r["alici"])} farklı alıcı &nbsp; · &nbsp; {sayi(r["sepet"])} oturum</div>'+notum)


def kart(l, apriori):
    if apriori:
        bas = "Apriori" if akademik else "Birlikte satın alınanlar"
        altbas = f"En az {alt} ayrı sepette birlikte alınan ürünler, en az %{gv} güven koşuluyla sıralanır."
        bos = (
            f'Bu ürün yalnızca {r["sepet"]} sepette var. En az {alt} ortak sepet gerekiyor.'
            if int(r["sepet"]) < alt
            else f"Hiçbir ürün hem {alt} ortak sepet hem de %{gv} güven koşulunu sağlamadı."
        )
    else:
        bas = "Ürün tabanlı filtreleme" if akademik else "Benzer müşterilerin tercihleri"
        altbas = f"En az {h} ortak alıcısı olan ürünler, alıcı gruplarının kosinüs benzerliğine göre sıralanır."
        bos = (
            f'Bu ürünün {r["alici"]} farklı alıcısı var. En az {h} ortak alıcıya ulaşılamaz.'
            if int(r["alici"]) < h
            else f"Başka hiçbir ürünle en az {h} ortak alıcı bulunamadı."
        )
    if not akademik:
        altbas = "Bu ürünü alanların aynı alışverişte tercih ettiği ürünler." if apriori else "Bu ürünü alan müşterilerin diğer alışverişleri de dikkate alınır."
        bos = "Bu ürün için yeterli veri bulunamadı. Başka bir ürün deneyin."
    metin = f'<div class="kart"><div class="ad">{bas}</div><div class="detay">{altbas}</div>'
    if not l:
        metin += "<br><b>Öneri yok</b><br>" + bos
    for v in l:
        y = v["aday"]
        olcu = (
            ("%" + sayi(100 * float(v["puan"]), 2) + " güven")
            if apriori
            else (sayi(v["puan"], 3) + " kosinüs")
        )
        birim = "ortak sepet" if apriori else "ortak alıcı"
        if not akademik:
            metin += f'<div class="sat"><span class="sira">{v["sira"]}</span><div>{ad_html(y)}<div class="detay">{alt_yazi(y)}</div></div></div>'
            continue
        metin += f'<div class="sat"><span class="sira">{v["sira"]}</span><div>{ad_html(y)}<div class="detay">{alt_yazi(y)}</div></div><div class="deger">{olcu}<div class="detay">{sayi(v["ortak"])} {birim}</div></div></div>'
    yaz(metin + "</div>")


sol, sag = st.columns(2)
with sol:
    kart(ap, True)
with sag:
    kart(cf, False)


def kodlar(l):
    return [x["aday"] for x in l]


if akademik:
    if kod == "5901987":
        yorum = "Veride bu ürünün kategori kodu apparel.glove. Eldiven bu kodun Türkçe karşılığıdır. Model, beden veya renk ayrıntısı bulunmuyor."
    elif kod == "5586142":
        v = cift["5586142-5528035"]
        yorum = f'5528035 ile birlikte satın alan {v["ayni_oturum_alan_kisi"]} kişi, ayrı alışverişlerde alan {v["yalniz_ayri_oturum_alan_kisi"]} kişi var. Toplam {v["ortak_alici"]} ortak alıcıya ulaşılıyor. Aday eşiği tam karşılıyor. Kosinüs puanı yalnızca 0,017.'
    elif ap and cf:
        if kodlar(ap) == kodlar(cf):
            yorum = "İki yöntem aynı ürünleri aynı sırada önerdi. Puanların ölçekleri farklı."
        elif kod == "5809911":
            yorum = ("C (5809910) aynı sepette daha sık görülüyor. B (5809912) daha küçük bir alıcı grubuna sahip olduğu için kosinüs sıralamasında öne geçiyor." if goster else "5809910 aynı sepette daha sık görülüyor. 5809912 daha küçük bir alıcı grubuna sahip olduğu için kosinüs sıralamasında öne geçiyor.")
        else:
            yorum = f"İki listede {len(set(kodlar(ap))&set(kodlar(cf)))} ortak öneri var. Biri aynı alışverişi, diğeri farklı oturumlar dahil aynı kişilerin tercihlerini dikkate alır."
    elif ap:
        yorum = "Sadece aynı oturuma dayalı kural bulundu."
    elif cf:
        yorum = "Ortak alıcı koşulunu karşılayan ürün var. Apriori için iki koşulun birlikte sağlanması gerekiyor."
    else:
        yorum = "Yeterli kanıt bulunmadığı için liste boş bırakıldı. Başka bir ürün seçebilirsiniz."
    yaz('<div class="yorum">' + yorum + "</div>")
    with st.expander("Ürün adı ve kategori bilgisinin kaynağı"):
        bilgi = etiket(kod)
        st.write("**Ürün kodu**", kod, " · **Marka**", marka(kod))
        st.write("**Kategori kimliği**", r["kategori_id"] or "Tekil kategori yok")
        st.write("**Ham kategori kodu**", bilgi.get("category_code") or "Tekil bir açıklama yok")
        if bilgi.get("ceviri"):
            st.write("**Kategori çevirisi**", bilgi["ceviri"])
        if bilgi.get("harf"):
            st.write("A, B, C ve D kodlarının dördü de Grattol markasına ve aynı kategori kimliğine bağlı. Üç aylık ham satın alma kayıtlarında en sık görülen fiyatları da aynı (" + sayi(bilgi["en_sik_fiyat"],2) + "). Bu bilgiler ürünün türünü, rengini veya modelini belirlemeye yetmiyor.")
            st.markdown("Sınıf örneği için [Grattol’un ürün gruplarından](https://grattol.ru/) jel oje seçildi. Dört renk adı ve renk işaretleri kurgusaldır. Anahtarı kapatınca kodlar ve hesaplanan değerler değişmez.")
        else:
            st.write("Kaynak dosyada ticari ürün adı alanı bulunmuyor. Bazı kayıtlarda kategori kodunun Türkçe karşılığı gösterilir. Bu kategori yalnızca seçilen ürünün grubunu tanımlar.")
        st.caption("Öneri puanları ve sıralamalar yalnız satın alma kayıtlarından hesaplandı.")
    with st.expander("Her müşteri tek sepet sayılırsa ne değişir?"):
        st.write(
            "Aynı kosinüs hesabında sadece gruplamayı değiştiriyoruz. Oturumda bir kişi iki alışveriş yaparsa iki satırı olabilir. Müşteri hesabında tüm alışverişleri tek satırda birleştirilir. Her ürün bir satırda bir kez sayılır."
        )
        for bas, l in [("Oturum başına bir sepet", ot), ("Müşteri başına bir sepet", cf)]:
            st.write(
                "**"
                + bas
                + "**  ·  "
                + (" / ".join(v["aday"] + " (" + sayi(v["puan"], 3) + ")" for v in l) or "Öneri yok")
            )
        st.caption(
            f"İki hesapta da en az {h} ortak gözlem aranır. Parantez içindeki sayı kosinüs puanıdır."
        )
    with st.expander("Puanları adım adım hesapla"):
        st.write("Kategori kimliği", r["kategori_id"] or "Bilinmiyor veya birden çok değer var")
        if ap:
            v = ap[0]
            st.write(f"**Apriori · {kod} → {v['aday']}**")
            st.write(
                f"Destek = {v['ortak']} / 97.054 = %{sayi(v['destek_yuzde'],3)}. Güven = {v['ortak']} / {v['girdi_adet']} = %{sayi(100*float(v['puan']),2)}."
            )
            st.write(
                f"Kaldıraç = güven / ({v['aday_adet']} / 97.054) = {sayi(v['lift'],2)}. Adayın başlangıç ürünü varken genel sıklığının kaç katı görüldüğünü anlatır. Sıralamada güven kullanılır."
            )
        if cf:
            for v in cf:
                st.write(
                    f"**{v['aday']}**  ·  {v['ortak']} / √({v['girdi_adet']} × {v['aday_adet']}) = {sayi(v['puan'],3)}"
                )
        if not (ap or cf):
            st.write("Eşikleri geçen aday olmadığı için puan gösterilemiyor.")
    with st.expander("İki yönteme eşit sayıda öneri hakkı verirsek ne olur?"):
        st.write(
            "15–29 Şubat 2020 testinde bir ürünü gösterip aynı alışverişteki diğer ürünleri sakladık. Önerilerin içinden en az biri saklanan ürünler arasındaysa bir isabet saydık."
        )
        hepsi = list(csv_oku("adil_test"))
        for grup, baslik in [
            ("Tümü", "Tüm sorgular"),
            ("Ortak", "İkisi de yanıtlıyor"),
            ("Eşit uzunluk", "Aynı sorguda eşit öneri sayısı"),
            ("Tam üç", "İkisi de üç aday veriyor"),
        ]:
            x, y = [r for r in hepsi if r["grup"] == grup and r["yontem"] in ("Apriori", "Alıcı")]
            st.markdown(
                f"**{baslik}** · {sayi(x['sorgu'])} sorgu  "
                + f"  \nApriori %{sayi(x['hit3_yuzde'],2)} &nbsp; | &nbsp; Ürün tabanlı %{sayi(y['hit3_yuzde'],2)}"
            )
        st.write(
            "Örneğin Apriori bir, ürün tabanlı yöntem üç öneri veriyorsa eşit uzunluk hesabında ikisinin de yalnızca ilk önerisine bakılır. Genel sonuçta ise ikisi de kendi listesini kullanır."
        )
        st.caption(
            "Katalog kapsamı kaç farklı ürüne öneri çıkabildiğini gösterir. Yukarıdaki yüzdeler aynı sepetteki ürünü bulma oranlarıdır."
        )
st.caption(
    "Kaynak · [Kaggle / Michael Kechinov](https://www.kaggle.com/datasets/mkechinov/ecommerce-events-history-in-cosmetics-shop) · [REES46](https://rees46.com) · Ürün düzeyinde özetler kullanılır."
)
