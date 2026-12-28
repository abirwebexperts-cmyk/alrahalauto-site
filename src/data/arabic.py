"""Arabic text for the Branch 1 pilot. Booking values are kept in the workshop's format."""
import html
import re

# WhatsApp messages. {make} is filled in from the make link or the make menu.
MSG = "السلام عليكم، أرغب في حجز موعد في الفرع الأول. سيارتي: "
MSG_MAKE = "السلام عليكم، أرغب في حجز موعد في الفرع الأول لسيارتي {make}. الموديل وسنة الصنع: "

MAKES = {
    "Mercedes-Benz":"مرسيدس بنز", "Mercedes-AMG":"مرسيدس AMG", "Maybach":"مايباخ",
    "BMW":"بي إم دبليو", "BMW M":"بي إم دبليو M", "MINI":"ميني", "Audi":"أودي",
    "Porsche":"بورشه", "Volkswagen":"فولكس فاغن", "Chevrolet":"شفروليه",
    "GMC":"جي إم سي", "Cadillac":"كاديلاك", "Ford":"فورد", "Jeep":"جيب",
    "Dodge":"دودج", "Ram":"رام", "Lincoln":"لينكون", "Chrysler":"كرايسلر",
    "Bentley":"بنتلي", "Rolls-Royce":"رولز رويس", "Aston Martin":"أستون مارتن",
    "Maserati":"مازيراتي", "Jaguar":"جاكوار", "Volvo":"فولفو", "Peugeot":"بيجو",
    "Renault":"رينو", "Alfa Romeo":"ألفا روميو",
}

CARDS = [
    ("mercedes-benz","مرسيدس بنز","إذا لاحظت أن جهة من السيارة تنخفض بعد الوقوف، أخبرنا أي جهة وكم ساعة بقيت السيارة متوقفة. نفحص نظام التعليق الهوائي حسب الطراز."),
    ("bmw","بي إم دبليو وميني","هل تظهر بقع زيت تحت السيارة؟ صورة لمكان البقعة تساعدنا عند فحص التسريب حول غطاء الصمامات وبيت فلتر الزيت."),
    ("audi-porsche-volkswagen","أودي وبورشه وفولكس فاغن","إذا تأخر تعشيق القير، أخبرنا هل يحدث ذلك عند الرجوع للخلف أم عند الانطلاق. نحدد نوع ناقل الحركة حسب طراز سيارتك."),
    ("american","السيارات الأمريكية","لتاهو ويوكن وإسكاليد وغيرها، نراجع أداء القير ونظام الدفع الرباعي والتبريد. إذا شعرت برجة، اذكر السرعة التي تظهر عندها."),
    ("european-luxury","السيارات الأوروبية والفاخرة","نفحص أعطال الكهرباء والتعليق والتكييف في سيارات مثل جاكوار ومازيراتي وبنتلي. أرسل سنة الصنع ونص التنبيه إن وجد."),
]
ISSUES = [
    ("ظهرت لمبة تحذير","ظهرت لمبة تحذير في الطبلون"),
    ("نتعة عند تبديل القير","أشعر بنتعة عند تبديل القير"),
    ("المكيف يضعف عند الوقوف","يضعف تبريد المكيف عند الوقوف"),
    ("صوت في نظام التعليق","أسمع صوتاً من نظام التعليق"),
]
FAQ = [
    ("هل أحتاج إلى معرفة اسم القطعة قبل الحجز؟","لا. صف لنا على واتساب ما لاحظته ومتى بدأ، ونحن نحدد الفحص المناسب لسيارتك."),
    ("كيف أعرف تكلفة الإصلاح؟","نفحص السيارة ونشرح لك نتيجة الفحص. نرسل عرض السعر على واتساب وننتظر موافقتك قبل بدء الإصلاح."),
    ("هل يمكنني التواصل بالعربية؟","نعم، يمكنك الاتصال بنا أو مراسلتنا بالعربية على واتساب. اذكر نوع السيارة والموديل وسنة الصنع وسبب الزيارة."),
    ("أين يقع الفرع الأول؟","في شارع جبل طارق، مقابل استاد الشارقة للكريكيت. ابحث عن اللوحة الصفراء التي تحمل اسم الرحال ورقم الفرع 1."),
    ("أين أحجز لسيارة رنج روفر أو لاند روفر؟","توجّه إلى ورشة الرحال الرئيسية المتخصصة في رنج روفر ولاند روفر. الورشتان في الشارع نفسه، لذا تأكد من مدخل الورشة قبل الوصول."),
]
LABELS = {
    **MAKES,
    "Skip to content":"انتقل إلى المحتوى", "Opening hours":"ساعات العمل",
    "Checking hours…":"جارٍ التحقق من الدوام…", "Sat – Thu":"السبت إلى الخميس",
    "8:00 AM – 10:00 PM":"٨ صباحاً إلى ١٠ مساءً", "Friday closed":"الجمعة مغلق",
    "WhatsApp":"واتساب", "Main":"القائمة الرئيسية","Mobile":"قائمة الهاتف",
    "Open menu":"فتح القائمة","Close menu":"إغلاق القائمة","Book on":"احجز عبر",
    "Call now":"اتصل الآن","Contact":"تواصل معنا","Services":"الخدمات","Models":"الطرازات",
    "Models and brands":"الطرازات والعلامات","Areas":"المناطق","Blog":"المدونة","New":"جديد",
    "Branch - 1":"الفرع الأول","Range Rover":"رنج روفر","Land Rover":"لاند روفر",
    "About":"من نحن","Gallery":"صور الورشة","Privacy":"الخصوصية","FAQ":"الأسئلة الشائعة",
    "Sitemap":"خريطة الموقع","Back to top":"العودة للأعلى","Email":"البريد الإلكتروني",
    "Also serviced":"ماركات أخرى","Areas we serve":"مناطق الخدمة","All areas":"كل المناطق",
    "All 23 services":"كل الخدمات","Visit Branch 1":"زيارة الفرع الأول",
    "Al Rahal Auto Maintenance – Branch 1,":"الرحال لصيانة السيارات، الفرع الأول،",
    "Jabel Tarek Street, opposite Sharjah Cricket Stadium,":"شارع جبل طارق، مقابل استاد الشارقة للكريكيت،",
    "Sharjah, United Arab Emirates":"الشارقة، الإمارات العربية المتحدة",
    "Get directions":"موقع الفرع",
    "Friday":"الجمعة","Closed":"مغلق","Ready to book?":"هل ترغب في الحجز؟",
    "Tell us your car and we reply on WhatsApp.":"أخبرنا عن سيارتك ونرد عليك على واتساب.",
    "Independent specialist workshop. Not affiliated with Jaguar Land Rover Limited; vehicle names are used for identification only.":"ورشة مستقلة غير تابعة لشركة جاكوار لاند روفر المحدودة. تُذكر أسماء السيارات للتعريف بها فقط.",
    "Book on WhatsApp":"احجز عبر واتساب","Book your service":"احجز موعداً","Close":"إغلاق",
    "Vehicle":"السيارة","Service & time":"الخدمة والموعد","Your details":"بياناتك",
    "Select your vehicle":"اختر السيارة","Model year":"سنة الصنع","Year":"السنة",
    "Service required":"الخدمة المطلوبة","Choose a service":"اختر الخدمة",
    "Plate number (optional)":"رقم اللوحة (اختياري)","e.g. Sharjah 2 12345":"مثال الشارقة 2 12345",
    "Describe the issue or request (optional)":"صف المشكلة أو طلبك (اختياري)",
    "e.g. rattle on cold start, sinks on the rear left overnight, AC not cold in traffic":"مثلاً، يضعف تبريد المكيف عند الوقوف في الزحام",
    "Preferred date":"التاريخ المناسب","Preferred time":"الوقت المناسب",
    "Please choose a time slot.":"اختر وقتاً للزيارة.",
    "Saturday – Thursday · 8:00 AM – 10:00 PM · Friday closed":"السبت إلى الخميس من ٨ صباحاً إلى ١٠ مساءً. الجمعة مغلق.",
    "Your name":"الاسم","Mobile number":"رقم الهاتف","How would you like to bring the car?":"كيف ستصل السيارة إلى الورشة؟",
    "I will drive in":"سأحضر بنفسي","Collection & delivery":"استلام وتوصيل","Recovery needed":"أحتاج إلى سطحة",
    "Collection address":"عنوان الاستلام","Area, building, landmark":"المنطقة، المبنى، أقرب معلم",
    "I would like to wait at the workshop while the work is done":"أرغب في الانتظار في الورشة حتى انتهاء العمل",
    "Back":"رجوع","Continue":"التالي","Send booking on WhatsApp":"أرسل الطلب عبر واتساب",
    "Tapping send opens WhatsApp with your booking pre-filled. Nothing is stored on this website.":"يفتح واتساب مع تفاصيل طلبك لتراجعها وترسلها. لا تُحفظ بيانات الحجز على الموقع.",
    "German":"ألمانية","European":"أوروبية","British":"بريطانية","American":"أمريكية","Other":"أخرى",
    "Servicing & diagnostics":"الصيانة والفحص","Engine & drivetrain":"المحرك ونقل الحركة",
    "Chassis & comfort":"التعليق وتجهيزات الراحة","Body & appearance":"الهيكل والطلاء","Not sure":"غير متأكد",
    "Periodic Service & Oil Change":"صيانة دورية وتغيير الزيت","Computer Diagnostics":"فحص بالكمبيوتر",
    "Pre-Purchase Inspection":"فحص قبل الشراء","Battery Replacement":"تغيير البطارية",
    "Engine Repair & Rebuild":"إصلاح المحرك وتوضيبه","Timing Belt & Chain Replacement":"تغيير سير وجنزير التوقيت",
    "Turbocharger Repair":"إصلاح التيربو","Gearbox & Transmission":"إصلاح القير وناقل الحركة",
    "Transfer Case & Differentials":"علبة التحويل والدفرنس","Engine & Gearbox Mounts":"كراسي المحرك والقير",
    "Oil Leak Repair":"إصلاح تسريب الزيت","Fuel System & Injectors":"نظام الوقود والبخاخات",
    "Cooling System & Overheating":"نظام التبريد وارتفاع الحرارة","Exhaust & DPF Cleaning":"تنظيف العادم وفلتر الجسيمات",
    "Air Suspension Repair":"إصلاح التعليق الهوائي","Brake Service & Repair":"صيانة الفرامل",
    "Steering & Rack Repair":"إصلاح نظام التوجيه","Wheel Alignment & Tyres":"ضبط الزوايا والإطارات",
    "Air Conditioning Service":"صيانة المكيف","Electrical & Wiring Repair":"إصلاح الكهرباء والأسلاك",
    "Infotainment & Electronics":"الشاشات والإلكترونيات","Body Repair & Paint":"السمكرة والصبغ",
    "Detailing & Ceramic Coating":"التلميع والسيراميك","I'm not sure — please advise":"أحتاج إلى مساعدة في تحديد الخدمة",
}

def localize(fragment):
    """Translate shared UI text while preserving input names, values and hooks."""
    def label(value):
        return html.escape(LABELS.get(html.unescape(value), html.unescape(value)), quote=True)
    def option(m):
        raw=m[1]
        return f'<option value="{html.escape(html.unescape(raw), quote=True)}">{label(raw)}</option>'
    fragment=re.sub(r'<option>([^<]+)</option>', option, fragment)
    fragment=re.sub(r'(aria-label|placeholder|label|alt)="([^"]*)"',lambda m:f'{m[1]}="{label(m[2])}"',fragment)
    return re.sub(r'>(\s*)([^<>\s](?:[^<>]*?[^<>\s])?)(\s*)<',lambda m:'>'+m[1]+label(m[2])+m[3]+'<',fragment)

LABELS.update({
    "Independent Range Rover & Land Rover specialists in Sharjah. More than 25 years of experience, dealer-level diagnostics and genuine parts, without dealer pricing.":"الرحال ورشة مستقلة في الشارقة بخبرة تتجاوز ٢٥ عاماً في رنج روفر ولاند روفر. يختص الفرع الأول بالسيارات الألمانية والأوروبية والأمريكية.",
    "Range Rover (Vogue)":"رنج روفر فوج","Range Rover Sport":"رنج روفر سبورت","Range Rover Velar":"رنج روفر فيلار","Range Rover Evoque":"رنج روفر إيفوك",
    "Land Rover Defender":"لاند روفر ديفندر","Land Rover Discovery":"لاند روفر ديسكفري","Bentley & Rolls-Royce":"بنتلي ورولز رويس",
    "Defender":"ديفندر","Discovery":"ديسكفري","Freelander":"فريلاندر",
    "Sharjah":"الشارقة","Dubai":"دبي","Downtown Dubai":"وسط مدينة دبي","Business Bay":"الخليج التجاري","Jumeirah":"جميرا",
    "Dubai Marina":"دبي مارينا","Al Barsha":"البرشاء","Dubai Silicon Oasis":"واحة دبي للسيليكون","Dubai Investment Park":"مجمع دبي للاستثمار",
    "Dubai South":"دبي الجنوب","Ajman":"عجمان","Umm Al Quwain":"أم القيوين","Ras Al Khaimah":"رأس الخيمة","Fujairah":"الفجيرة","Abu Dhabi":"أبوظبي","Al Ain":"العين",
    "Branch 1 workshop photos":"صور الفرع الأول","Show angled workshop view":"عرض المدخل الجانبي","Show front workshop view":"عرض الواجهة الأمامية",
    "Pause photo rotation":"إيقاف تبديل الصور","Play photo rotation":"تشغيل تبديل الصور",
    "Al Rahal Auto Maintenance Branch 1 workshop on Jabel Tarek Street, Sharjah":"ورشة الرحال، الفرع الأول، شارع جبل طارق في الشارقة",
    "Citroën":"سيتروين","Fiat":"فيات","Tesla":"تسلا","Korean":"كورية","Hyundai":"هيونداي","Kia":"كيا","Genesis":"جينيسيس",
})
for hour in [8,9,10,11]:
    LABELS[f"{hour}:00 AM"]=f"{hour} صباحاً"
for hour, part in {12:"ظهراً",1:"ظهراً",2:"ظهراً",3:"عصراً",4:"عصراً",5:"مساءً",6:"مساءً",7:"مساءً",8:"مساءً",9:"مساءً"}.items():
    LABELS[f"{hour}:00 PM"]=f"{hour} {part}"
