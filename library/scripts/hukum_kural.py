"""Mevsûa dipnotundan hadis hükmünü çıkarır. Eski kural (sözcük arama) Hasan-ı Basrî'nin adını “hasen”, Sahîh-i Buhârî'yi “sahih” sayıyordu."""
import re
def _n(t):
    t=re.sub('[\u064b-\u0652\u0670\u0640\u200e\u200f\u00ad]','',t or '')
    return re.sub(r'\s+',' ',t)
# her dipnot ayrı: yalnız tahrîc yapan dipnotlara bakılır
TAH=re.compile(r'أخرج|عزاه|رواه|علقه|أورده|سنده|إسناده|إسناد|^\W*تفسير')
AD=re.compile(r'صحيح (?:البخاري|مسلم|ابن|أبي|الجامع|سنن|الترغيب|الأدب|وضعيف|السيرة|الترمذي)|(?:في|شرط|رجال|رواة) (?:ال)?صحيح(?:ين)?|الأحاديث الضعيفة|السلسلة|حسن (?:بن|ابن|البصري)|في موضوع|الضعفاء')
def _bm(t):
    """Hadisin kendisi Buhârî ya da Müslim'de mi?"""
    t=re.sub(r'\([^)]*\)|[٠-٩]+\s*/\s*[٠-٩]+(?:-[٠-٩]+)?','',t)
    m=re.search(r'أخرجه ([^.]*)',t)
    if not m or 'دون ذكر' in t or 'أصله' in t: return False
    c=re.split(r'من طريق|كما في',m[1])[0]
    return bool(re.search(r'البخاري(?! في)|مسلم(?! بن)',c))
def hukum(foot):
    """Dipnottaki hadis hükmü. Karşıt hükümler varsa 'tartışmalı'. Emin olunmayan yerde None."""
    seg=[s for s in re.split(r'[٠-٩]{1,2}(?=[^٠-٩\s/‏().،\-:])',_n(foot)) if TAH.search(s)]
    t=' '.join(seg)
    if not t: return None
    t=re.sub(r'صحيفة صالحة[^.]*|ما لم تأت بمنكر[^.]*',' # ',t)
    bm=_bm(t);t0=t
    t=AD.sub(' # ',t)
    neg=re.search(r'(?:لا|لم|غير|ليس|ولا) (?:يصح|صحيح|بصحيح|يثبت)',t)
    t2=re.sub(r'(?:لا|لم|غير|ليس|ولا) (?:يصح|صحيح|بصحيح|يثبت)',' # ',t)
    W=lambda p:bool(re.search(r'(?<![\u0621-\u064a])[وفب]?(?:'+p+r')(?![\u0621-\u064a])',t2))
    mv=W('موضوع|مكذوب|موضوعة'); cz=W('ضعيف جدا|واه|متروك|متهم بالكذب|كذاب|يضع الحديث|ضعيفة جدا')
    mk=W('منكر|منكرة|باطل'); 
    zy=W('ضعيف|ضعيفة|ضعفه|ضعفوه|منقطع|منقطعة|انقطاع|مجهول|مجهولة|لجهالة|جهالة|ضعيفان|لين|لضعف') or bool(neg)
    sh=W('صحيح|صحيحة|صححه|صحاح'); hs=W('حسن|حسنة|حسنه|حسان|جيد|جيدة'); ms=W('مرسل|مرسلا|مرسلة|مراسيل')
    # kitap adıyla verilen hüküm: Elbânî'nin iki dizisi ve İbnü'l-Cevzî'nin Mevzûât'ı
    zy=zy or bool(re.search(r'الألباني[^.]{0,25} الضعيفة',t0))
    sh=sh or bool(re.search(r'الألباني[^.]{0,25} الصحيحة',t0))
    mv=mv or bool(re.search(r'ابن الجوزي[^.]{0,40}الموضوعات',t0))
    cz=cz or bool(re.search(r'يروي الموضوعات|الثقات بالبواطيل|يروي عن الثقات الموضوعات',t0))
    iyi=sh or hs; kotu=mv or cz or mk or zy
    if bm and not mv: return 'sahih'
    if iyi and kotu: return 'tartışmalı'
    if iyi and ms: return None   # yolun biri kopuk: tek sözle özetlenemez
    if mv: return 'mevzû'
    if cz: return 'çok zayıf'
    if mk: return 'münker'
    if zy: return 'zayıf'
    if sh: return 'sahih'
    if hs: return 'hasen'
    if ms: return 'mürsel'
    return None
