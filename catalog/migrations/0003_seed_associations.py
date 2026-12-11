"""
Put the member-association registry into the database.

The public Associations page listed fifty associations while the control panel
listed none. The page was rendering a list bundled into the frontend, and the
table behind the panel had never been filled: `seed_content` reads
seed/content.json, which is excluded from both git and the Docker image, so it
cannot run on the server, and a deploy runs nothing but `migrate`.

A migration is the one thing every deploy does run, and it runs exactly once.
That second property is the point: after this the control panel is the only
source of truth, and nothing here ever puts back a row an editor has removed.

The rows are the registry as the site was showing it on the day this was
written — frontend `src/data/associations.ts`, itself taken from
uyushmalar_tartib_raqam_bilan.docx — in the same order, with the same slugs, so
every published `/uyushmalar/<slug>` URL keeps resolving.
"""

from django.db import migrations

#: Frozen copy. Do not edit to change an association — use the control panel.
#: Absent keys are blank: the registry carries names only, and a chairman or a
#: phone number is on record for some entries and not for others.
REGISTRY = [
    {
        "slug": "agribusiness-association",
        "name_uz": "Agrobiznes uyuşmasi",
        "name_ru": "Ассоциация агробизнеса",
        "name_en": "Agribusiness Association",
        "activity_uz": "Õzbekiston fermerlarini birlaştiradi",
        "activity_ru": "Объединяет фермеров Узбекистана",
        "activity_en": "Unites farmers of Uzbekistan",
        "chairman": "Komoliddin Ikromov",
        "phone": "+998 90 349 08 8",
    },
    {
        "slug": "association-of-jewellers-of-uzbekistan-ozbekzargarsanoati",
        "name_uz": "Õzbekiston zargarlari uyuşmasi «Õzbekzargarsanoati»",
        "name_ru": "Ассоциация ювелиров Узбекистана «O'zbekzargarsanoati»",
        "name_en": "Association of Jewellers of Uzbekistan \"O'zbekzargarsanoati\"",
        "chairman": "Davron Samarov",
        "phone": "+998 99 888 07 07",
    },
    {
        "slug": "chamber-of-auditors",
        "name_uz": "Auditorlar palatasi",
        "name_ru": "Палата аудиторов",
        "name_en": "Chamber of Auditors",
        "chairman": "Nematulla Karimov",
        "phone": "+998 90 167 94 49",
    },
    {
        "slug": "association-of-banks-of-uzbekistan",
        "name_uz": "Õzbekiston banklari assotsiatsiyasi",
        "name_ru": "Ассоциация банков Узбекистана",
        "name_en": "Association of Banks of Uzbekistan",
        "chairman": "Doniyor",
        "phone": "+998 90 919 41 46",
    },
    {
        "slug": "association-of-business-women-of-uzbekistan-tadbirkor-ayol",
        "name_uz": "«Tadbirkor ayol» Õzbekiston işbilarmon ayollar assotsiatsiyasi",
        "name_ru": "Ассоциация деловых женщин Узбекистана «Tadbirkor ayol»",
        "name_en": "Association of Business Women of Uzbekistan \"Tadbirkor ayol\"",
        "chairman": "Mahmudova Gulnora G'ulomnazarovna",
        "phone": "+998 97 464 37 52",
    },
    {
        "slug": "hunarmand-association",
        "name_uz": "«Hunarmand» uyuşmasi",
        "name_ru": "Ассоциация «Hunarmand»",
        "name_en": "Hunarmand Association",
        "chairman": "U. Abdullayev",
    },
    {
        "slug": "association-of-customs-brokers",
        "name_uz": "Bojxona brokerlari uyuşmasi",
        "name_ru": "Ассоциация таможенных брокеров",
        "name_en": "Association of Customs Brokers",
        "chairman": "Arsen Olegovich",
        "phone": "+998 90 187 85 98",
    },
    {
        "slug": "construction-association-of-uzbekistan",
        "name_uz": "Õzbekiston quriliş assotsiatsiyasi",
        "name_ru": "Строительная ассоциация Узбекистана",
        "name_en": "Construction Association of Uzbekistan",
        "chairman": "Jorabek Matiyakubov",
        "phone": "+998 99 814 01 85",
    },
    {
        "slug": "association-of-exporters-of-uzbekistan",
        "name_uz": "Õzbekiston eksportçilari uyuşmasi",
        "name_ru": "Ассоциация экспортёров Узбекистана",
        "name_en": "Association of Exporters of Uzbekistan",
        "chairman": "Yorqin Malikov",
        "phone": "+998 99 702 00 00",
    },
    {
        "slug": "association-of-medical-equipment-manufacturers-and-suppliers-of-uzbekistan",
        "name_uz": "Õzbekiston tibbiyot asbob-uskunalari işlab çiqaruvçilari va yetkazib beruvçilari uyuşmasi",
        "name_ru": "Ассоциация производителей и поставщиков медицинского оборудования Узбекистана",
        "name_en": "Association of Medical Equipment Manufacturers and Suppliers of Uzbekistan",
    },
    {
        "slug": "association-of-miners-of-uzbekistan",
        "name_uz": "Õzbekiston konçilar uyuşmasi",
        "name_ru": "Ассоциация горняков Узбекистана",
        "name_en": "Association of Miners of Uzbekistan",
        "chairman": "Sarvar Mirzayev",
        "phone": "+998 99 536 36 26",
    },
    {
        "slug": "association-of-non-governmental-educational-institutions",
        "name_uz": "Nodavlat ta'lim muassasalari uyuşmasi",
        "name_ru": "Ассоциация негосударственных образовательных учреждений",
        "name_en": "Association of Non-governmental Educational Institutions",
        "chairman": "Anvar Yusupov",
        "phone": "+998 90 986 33 77",
    },
    {
        "slug": "association-of-oil-product-traders-of-the-republic-of-uzbekistan",
        "name_uz": "Õzbekiston Respublikasi neft mahsulotlari savdogarlari uyuşmasi",
        "name_ru": "Ассоциация торговцев нефтепродуктами Республики Узбекистан",
        "name_en": "Association of Oil Product Traders of the Republic of Uzbekistan",
        "chairman": "Saidalim Saidabboshon",
        "phone": "+998 99 485 44 55",
    },
    {
        "slug": "association-of-textile-workers-of-uzbekistan",
        "name_uz": "Õzbekiston tõqimaçilari uyuşmasi",
        "name_ru": "Ассоциация текстильщиков Узбекистана",
        "name_en": "Association of Textile Workers of Uzbekistan",
    },
    {
        "slug": "employers-association",
        "name_uz": "Iş beruvçilar uyuşmasi",
        "name_ru": "Ассоциация работодателей",
        "name_en": "Employers' Association",
    },
    {
        "slug": "food-industry-association-of-uzbekistan",
        "name_uz": "Õzbekiston oziq-ovqat sanoati uyuşmasi",
        "name_ru": "Ассоциация пищевой промышленности Узбекистана",
        "name_en": "Food Industry Association of Uzbekistan",
        "chairman": "Bahodir Umirshayxov",
        "phone": "+998 97 771 11 17",
    },
    {
        "slug": "franchise-association-of-uzbekistan",
        "name_uz": "Õzbekiston françayzing assotsiatsiyasi",
        "name_ru": "Ассоциация франчайзинга Узбекистана",
        "name_en": "Franchise Association of Uzbekistan",
        "chairman": "Murod Azamov",
        "phone": "+998 90 806 58 66",
    },
    {
        "slug": "fruit-and-vegetable-growing-association",
        "name_uz": "Meva-sabzavotçilik uyuşmasi",
        "name_ru": "Ассоциация плодоовощеводства",
        "name_en": "Fruit and Vegetable Growing Association",
        "chairman": "Komoliddin",
        "phone": "+998 90 349 08 81",
    },
    {
        "slug": "meyos-furniture-and-woodworking-industry-association",
        "name_uz": "MEYOS mebel va yoğoçsozlik sanoati uyuşmasi",
        "name_ru": "Ассоциация мебельной и деревообрабатывающей промышленности «MEYOS»",
        "name_en": "MEYOS Furniture and Woodworking Industry Association",
        "chairman": "Aziz",
        "phone": "+998 90 888 49 99",
    },
    {
        "slug": "alternative-energy-association",
        "name_uz": "Muqobil energetika uyuşmasi",
        "name_ru": "Ассоциация альтернативной энергетики",
        "name_en": "Alternative Energy Association",
        "chairman": "Aziz",
        "phone": "+998 90 352 07 00",
    },
    {
        "slug": "hoteliers-association-of-uzbekistan",
        "name_uz": "Õzbekiston mehmonxonalar uyuşmasi",
        "name_ru": "Ассоциация отельеров Узбекистана",
        "name_en": "Hoteliers Association of Uzbekistan",
        "chairman": "F. Abdullayeva",
    },
    {
        "slug": "marketing-association-of-uzbekistan",
        "name_uz": "Õzbekiston marketing uyuşmasi",
        "name_ru": "Маркетинговая ассоциация Узбекистана",
        "name_en": "Marketing Association of Uzbekistan",
        "chairman": "Diyor Mirzamuhammedov",
        "phone": "+998 97 333 44 45",
    },
    {
        "slug": "uzbekistan-and-turkey-business-people-association-utid",
        "name_uz": "«UTID» Õzbekiston va Turkiya işbilarmonlari uyuşmasi",
        "name_ru": "Ассоциация деловых людей Узбекистана и Турции «UTID»",
        "name_en": "Uzbekistan and Turkey Business People Association \"UTID\"",
        "chairman": "Ulugbek",
        "phone": "+998 93 502 32 62",
    },
    {
        "slug": "association-of-freight-forwarders",
        "name_uz": "Ekspeditorlar uyuşmasi",
        "name_ru": "Ассоциация экспедиторов",
        "name_en": "Association of Freight Forwarders",
        "chairman": "Hokim Matchonov",
        "phone": "+998 90 185 54 00",
    },
    {
        "slug": "association-of-builders",
        "name_uz": "Quruvçilar uyuşmasi",
        "name_ru": "Ассоциация строителей",
        "name_en": "Association of Builders",
        "chairman": "Holmatov",
        "phone": "+998 90 990 97 69",
    },
    {
        "slug": "volunteers-association",
        "name_uz": "Kõngillilar uyuşmasi",
        "name_ru": "Ассоциация волонтёров",
        "name_en": "Volunteers Association",
        "phone": "+998 90 188 08 11",
    },
    {
        "slug": "hi-china-international-youth-development-alliance",
        "name_uz": "Hi China xalqaro yoşlarni rivojlantiriş alyansi",
        "name_ru": "Международный альянс развития молодёжи «Hi China»",
        "name_en": "Hi China International Youth Development Alliance",
    },
    {
        "slug": "plumbers-association",
        "name_uz": "Santexniklar uyuşmasi",
        "name_ru": "Ассоциация сантехников",
        "name_en": "Plumbers Association",
        "chairman": "Sadikov Maruf",
        "phone": "+998 90 910 70 75",
    },
    {
        "slug": "association-for-sustainable-development-of-tourism",
        "name_uz": "Turizmni barqaror rivojlantiriş uyuşmasi",
        "name_ru": "Ассоциация устойчивого развития туризма",
        "name_en": "Association for Sustainable Development of Tourism",
    },
    {
        "slug": "association-of-drivers-of-uzbekistan",
        "name_uz": "Õzbekiston haydovçilari uyuşmasi",
        "name_ru": "Ассоциация водителей Узбекистана",
        "name_en": "Association of Drivers of Uzbekistan",
        "chairman": "Ravshan Agzamov",
        "phone": "+998 99 858 34 34",
    },
    {
        "slug": "association-of-gastronomic-tourism-of-uzbekistan",
        "name_uz": "Õzbekiston gastronomik turizm uyuşmasi",
        "name_ru": "Ассоциация гастрономического туризма Узбекистана",
        "name_en": "Association of Gastronomic Tourism of Uzbekistan",
        "chairman": "Gulnoza Odilova",
        "phone": "+998 90 354 35 58",
    },
    {
        "slug": "association-of-internet-entrepreneurs-of-uzbekistan",
        "name_uz": "Õzbekiston internet tadbirkorlari uyuşmasi",
        "name_ru": "Ассоциация интернет-предпринимателей Узбекистана",
        "name_en": "Association of Internet Entrepreneurs of Uzbekistan",
        "chairman": "S. Akbarxo'djayeva",
    },
    {
        "slug": "association-of-tourism-and-investors",
        "name_uz": "Turizm va investorlar uyuşmasi",
        "name_ru": "Ассоциация туризма и инвесторов",
        "name_en": "Association of Tourism and Investors",
    },
    {
        "slug": "national-transport-association",
        "name_uz": "Milliy transport uyuşmasi",
        "name_ru": "Национальная транспортная ассоциация",
        "name_en": "National Transport Association",
    },
    {
        "slug": "tourism-development-association",
        "name_uz": "Turizmni rivojlantiriş uyuşmasi",
        "name_ru": "Ассоциация развития туризма",
        "name_en": "Tourism Development Association",
        "chairman": "Dilshod Odilov",
        "phone": "+998 90 916 01 11",
    },
    {
        "slug": "e-commerce-association",
        "name_uz": "Elektron tijorat uyuşmasi",
        "name_ru": "Ассоциация электронной коммерции",
        "name_en": "E-commerce Association",
    },
    {
        "slug": "association-of-umrah-pilgrimage-travel-agencies",
        "name_uz": "Umra ziyorati turagentliklari uyuşmasi",
        "name_ru": "Ассоциация турагентств по паломничеству умра",
        "name_en": "Association of Umrah Pilgrimage Travel Agencies",
    },
    {
        "slug": "hr-business-partners-association",
        "name_uz": "HR biznes hamkorlari uyuşmasi",
        "name_ru": "Ассоциация HR бизнес-партнёров",
        "name_en": "HR Business Partners Association",
        "chairman": "Madina Bilalova",
        "phone": "+998 97 702 28 88",
    },
    {
        "slug": "womens-association",
        "name_uz": "Xotin-qizlar uyuşmasi",
        "name_ru": "Ассоциация женщин",
        "name_en": "Women's Association",
    },
    {
        "slug": "association-of-professional-managers-and-housing-service-organisations",
        "name_uz": "Professional boşqaruvçilar va uy-joy xizmat kõrsatiş taşkilotlari uyuşmasi",
        "name_ru": "Ассоциация профессиональных управляющих и организаций жилищно-коммунального обслуживания",
        "name_en": "Association of Professional Managers and Housing Service Organisations",
    },
    {
        "slug": "uzbekistan-china-business-association",
        "name_uz": "Õzbekiston-Xitoy biznes assotsiatsiyasi",
        "name_ru": "Узбекско-китайская бизнес-ассоциация",
        "name_en": "Uzbekistan–China Business Association",
    },
    {
        "slug": "national-association-of-accountants-and-auditors-of-uzbekistan",
        "name_uz": "Õzbekiston buxgalterlar va auditorlar milliy assotsiatsiyasi",
        "name_ru": "Национальная ассоциация бухгалтеров и аудиторов Узбекистана",
        "name_en": "National Association of Accountants and Auditors of Uzbekistan",
    },
    {
        "slug": "medical-tourism-association-of-the-republic-of-uzbekistan",
        "name_uz": "Õzbekiston Respublikasi tibbiy turizm assotsiatsiyasi",
        "name_ru": "Ассоциация медицинского туризма Республики Узбекистан",
        "name_en": "Medical Tourism Association of the Republic of Uzbekistan",
    },
    {
        "slug": "world-association-of-youth-of-uzbekistan",
        "name_uz": "Õzbekiston yoşlari umumjahon assotsiatsiyasi",
        "name_ru": "Всемирная ассоциация молодёжи Узбекистана",
        "name_en": "World Association of Youth of Uzbekistan",
    },
    {
        "slug": "ozsanoatqurilishmateriallari-association",
        "name_uz": "«Õzsanoatqurilişmateriallari» uyuşmasi",
        "name_ru": "Ассоциация «O'zsanoatqurilishmateriallari»",
        "name_en": "O'zsanoatqurilishmateriallari Association",
    },
    {
        "slug": "association-for-the-development-of-the-defence-industry",
        "name_uz": "Harbiy sanoatni rivojlantiriş uyuşmasi",
        "name_ru": "Ассоциация развития военной промышленности",
        "name_en": "Association for the Development of the Defence Industry",
    },
    {
        "slug": "association-of-architects-and-designers",
        "name_uz": "Arxitektorlar va dizaynerlar uyuşmasi",
        "name_ru": "Ассоциация архитекторов и дизайнеров",
        "name_en": "Association of Architects and Designers",
    },
    {
        "slug": "association-of-leasing-companies",
        "name_uz": "Lizingçilar uyuşmasi",
        "name_ru": "Ассоциация лизинговых компаний",
        "name_en": "Association of Leasing Companies",
    },
    {
        "slug": "islamic-finance-association",
        "name_uz": "Islom moliyasi uyuşmasi",
        "name_ru": "Ассоциация исламского финансирования",
        "name_en": "Islamic Finance Association",
    },
    {
        "slug": "electrical-engineering-association",
        "name_uz": "Elektro texnika uyuşmasi",
        "name_ru": "Ассоциация электротехники",
        "name_en": "Electrical Engineering Association",
    },
]


def seed_registry(apps, schema_editor):
    Association = apps.get_model("catalog", "Association")
    manager = Association.objects.using(schema_editor.connection.alias)

    # Any existing row means someone has already been managing this table — a
    # database filled by `seed_content`, or by hand. Merging a second copy of
    # the registry into that would duplicate every association whose English
    # name, and therefore slug, has since been edited.
    if manager.exists():
        return

    # `bulk_create` skips `save()` and the `pre_save` signal, so nothing here is
    # derived: each slug is spelled out above, and the Uzbek text is already in
    # the reformed alphabet (catalog.tests checks both against the live code).
    manager.bulk_create(
        Association(order=order, is_published=True, **entry)
        for order, entry in enumerate(REGISTRY)
    )


class Migration(migrations.Migration):

    dependencies = [
        ("catalog", "0002_alter_partner_options_alter_partnergroup_options_and_more"),
    ]

    operations = [
        # Reversing is a no-op on purpose. By the time anyone rolls back, these
        # rows are the editors' content, not this migration's to delete.
        migrations.RunPython(seed_registry, migrations.RunPython.noop),
    ]
