"""Тексты интерфейса учителя на русском и узбекском (латиница).

Узбекские тексты — ЧЕРНОВИК, на проверку владельцу.
Сообщения владельцу (администратору) — только на русском, они прямо в коде меню.
"""

TEXTS = {
    "no_access": {
        "ru": "Здравствуйте. Это служебный бот учебного центра, доступ к нему есть только у сотрудников.\n\n"
              "Ваш Telegram ID: {id}\n"
              "Передайте этот номер администратору центра. После того как вас добавят, отправьте /start.\n\n"
              "Если вы ученик центра — откройте ссылку-приглашение, которую прислал учитель.",
        "uz": "Assalomu alaykum. Bu oʻquv markazining xizmat boti, undan faqat xodimlar foydalana oladi.\n\n"
              "Sizning Telegram ID raqamingiz: {id}\n"
              "Ushbu raqamni markaz administratoriga yuboring. Sizni qoʻshganlaridan soʻng /start yuboring.\n\n"
              "Agar siz markaz oʻquvchisi boʻlsangiz — oʻqituvchi yuborgan taklif havolasini oching.",
    },
    "my_id": {
        "ru": "Ваш Telegram ID: {id}",
        "uz": "Sizning Telegram ID raqamingiz: {id}",
    },
    "hello_teacher": {
        "ru": "Здравствуйте, {name}! Выберите группу:",
        "uz": "Assalomu alaykum, {name}! Guruhni tanlang:",
    },
    "no_groups": {
        "ru": "Здравствуйте, {name}.\n\nЗа вами пока не закреплено ни одной группы. "
              "Обратитесь к администратору центра, затем отправьте /start.",
        "uz": "Assalomu alaykum, {name}.\n\nSizga hozircha birorta guruh biriktirilmagan. "
              "Markaz administratoriga murojaat qiling, soʻng /start yuboring.",
    },
    "group_chosen": {
        "ru": "{header}\n\nОткройте журнал группы кнопкой внизу, под полем ввода.",
        "uz": "{header}\n\nGuruh jurnalini pastdagi tugma bilan oching.",
    },
    "btn_attendance": {"ru": "✅ Посещаемость", "uz": "✅ Davomat"},
    "btn_weekly": {"ru": "📝 Недельный отчёт", "uz": "📝 Haftalik hisobot"},
    "btn_weekly_part": {"ru": "📝 Отчёт {i}/{n}", "uz": "📝 Hisobot {i}/{n}"},
    "btn_topic": {"ru": "📚 Тема", "uz": "📚 Mavzu"},
    "saved_att": {
        "ru": "Сохранено: посещаемость {group} за {date} — {n} учеников, опозданий {late}, пропусков {absent}.",
        "uz": "Saqlandi: {group} davomati, {date} — {n} oʻquvchi, kechikkan {late}, kelmagan {absent}.",
    },
    "saved_wk": {
        "ru": "Сохранено: недельный отчёт {group}, неделя {week} — {n} учеников.",
        "uz": "Saqlandi: {group} haftalik hisoboti, {week} haftasi — {n} oʻquvchi.",
    },
    "wk_all_done": {"ru": "Все ученики заполнены ✅", "uz": "Barcha oʻquvchilar toʻldirildi ✅"},
    "wk_left": {
        "ru": "Ещё не заполнены ({k}): {names}",
        "uz": "Hali toʻldirilmagan ({k}): {names}",
    },
    "saved_topic": {"ru": "Сохранено: тема {group} — {topic}", "uz": "Saqlandi: {group} mavzusi — {topic}"},
    "late_delivery": {
        "ru": "Получено {when}, сохранено.",
        "uz": "{when} qabul qilindi, saqlandi.",
    },
    "duplicate": {
        "ru": "Эти данные уже были сохранены — повтор не записан.",
        "uz": "Bu maʼlumotlar allaqachon saqlangan — takror yozilmadi.",
    },
    "skipped_foreign": {
        "ru": "Не сохранено для {k} учеников: их нет в этой группе (возможно, их перевели). Откройте форму заново.",
        "uz": "{k} oʻquvchi uchun saqlanmadi: ular bu guruhda emas (ehtimol, koʻchirilgan). Shaklni qayta oching.",
    },
    "form_rejected": {
        "ru": "Форма не сохранена: {reason}",
        "uz": "Shakl saqlanmadi: {reason}",
    },
    "err_bad_data": {"ru": "данные повреждены.", "uz": "maʼlumotlar buzilgan."},
    "err_not_your_group": {"ru": "эта группа вам не назначена.", "uz": "bu guruh sizga biriktirilmagan."},
    "err_date": {
        "ru": "дата урока — не раньше чем 7 дней назад и не в будущем.",
        "uz": "dars sanasi — 7 kundan oldin emas va kelajakda emas.",
    },
    "err_week": {"ru": "можно заполнить только текущую или прошлую неделю.",
                 "uz": "faqat joriy yoki oʻtgan haftani toʻldirish mumkin."},
    "err_questions": {"ru": "вопросы недели изменились — откройте форму заново.",
                      "uz": "hafta savollari oʻzgardi — shaklni qayta oching."},
    "err_criteria": {"ru": "критерии оценки изменились — откройте приложение заново.",
                     "uz": "baholash mezonlari oʻzgardi — ilovani qayta oching."},
    "err_topics_full": {"ru": "у ученика слишком много тем — уберите старые и сохраните ещё раз.",
                        "uz": "oʻquvchida mavzular juda koʻp — eskilarini olib tashlang va qayta saqlang."},
    "saved_pf": {
        "ru": "Сохранено: навыки и темы {group} — учеников: {n} (оценки: {rated}, изменений тем: {topics}).",
        "uz": "Saqlandi: {group} koʻnikmalari va mavzulari — oʻquvchilar: {n} (baholar: {rated}, mavzu oʻzgarishi: {topics}).",
    },
    "btn_all_groups": {"ru": "🛟 Все группы", "uz": "🛟 Barcha guruhlar"},
    "support_pick": {
        "ru": "Вы — саппорт-учитель: можно работать в любой группе центра. Выберите группу:",
        "uz": "Siz — yordamchi oʻqituvchisiz: markazning istalgan guruhida ishlash mumkin. Guruhni tanlang:",
    },
    "support_chosen": {
        "ru": "Группа {group} (учитель: {teacher}). Откройте журнал кнопкой «📱 {group}» внизу.",
        "uz": "{group} guruhi (oʻqituvchi: {teacher}). Jurnalni pastdagi «📱 {group}» tugmasi bilan oching.",
    },
    "support_no_groups": {"ru": "В центре пока нет групп.", "uz": "Markazda hozircha guruh yoʻq."},
    "err_att_off": {"ru": "посещаемость выключена владельцем.", "uz": "davomat markaz egasi tomonidan oʻchirilgan."},
    "err_no_students": {"ru": "ни один ученик не из этой группы.", "uz": "birorta oʻquvchi bu guruhdan emas."},
    "btn_exam": {"ru": "🎓 Экзамен", "uz": "🎓 Imtihon"},
    "btn_cards": {"ru": "📤 Карточки для родителей", "uz": "📤 Ota-onalar uchun kartalar"},
    "saved_exam": {
        "ru": "Сохранено: экзамен {group}, {stage} — сдали {passed}, повтор {repeat}.",
        "uz": "Saqlandi: {group} imtihoni, {stage} — topshirdi {passed}, qayta {repeat}.",
    },
    "saved_decision": {
        "ru": "Сохранено: решение по станции {stage} ({group}) — переходят {passed}, остаются {repeat}.",
        "uz": "Saqlandi: {stage} bosqichi boʻyicha qaror ({group}) — oʻtadi {passed}, qoladi {repeat}.",
    },
    "group_advanced": {"ru": "Группа переходит на станцию {stage}.", "uz": "Guruh {stage} bosqichiga oʻtadi."},
    "repeat_names": {
        "ru": "Остаются на повтор: {names}. Владельцу стоит решить, в какую группу их перевести.",
        "uz": "Qayta oʻqiydi: {names}. Ularni qaysi guruhga oʻtkazishni markaz egasi hal qiladi.",
    },
    "fork_wait": {
        "ru": "Сдали, но путь не выбран: {names}. Выберите CEFR или IELTS (владелец: карточка ученика → Станция).",
        "uz": "Topshirdi, lekin yoʻl tanlanmagan: {names}. CEFR yoki IELTSni tanlang (markaz egasi orqali).",
    },
    "other_stage": {
        "ru": "Не учтены (стоят на другой станции): {names}.",
        "uz": "Hisobga olinmadi (boshqa bosqichda): {names}.",
    },
    "err_scores_unset": {
        "ru": "для этой станции владелец ещё не задал проходной и максимальный балл.",
        "uz": "bu bosqich uchun markaz egasi oʻtish va maksimal ballni hali kiritmagan.",
    },
    "err_reason": {
        "ru": "если решение отличается от балла, укажите причину.",
        "uz": "qaror balldan farq qilsa, sababini yozing.",
    },
    "err_stage": {"ru": "станция группы изменилась — откройте форму заново.",
                  "uz": "guruh bosqichi oʻzgardi — shaklni qayta oching."},
    "cards_none": {
        "ru": "Карточек нет: за неделю {week} ещё нет ни одного заполненного отчёта.",
        "uz": "Kartalar yoʻq: {week} haftasi uchun hali birorta hisobot toʻldirilmagan.",
    },
    "cards_caption": {"ru": "{name} — неделя {week}", "uz": "{name} — {week} haftasi"},
    "cards_done": {"ru": "Готово: карточек {n}. Перешлите каждую родителю.", "uz": "Tayyor: {n} ta karta. Har birini ota-onaga yuboring."},
    "cards_skipped": {"ru": "Без карточки:", "uz": "Kartasiz:"},
    "cards_no_report": {"ru": "нет отчёта за неделю", "uz": "hafta hisoboti yoʻq"},
    "cards_no_consent": {"ru": "нет отметки о согласии родителя", "uz": "ota-ona roziligi belgilanmagan"},
    "cards_wait": {"ru": "Рисую карточки: {n} шт…", "uz": "Kartalar tayyorlanmoqda: {n} ta…"},
    "choose_group_first": {"ru": "Сначала выберите группу: /start", "uz": "Avval guruhni tanlang: /start"},
    "btn_hints": {"ru": "⚠️ Подсказки", "uz": "⚠️ Maslahatlar"},
    "hints_none": {"ru": "По группе {group} подсказок нет 👍", "uz": "{group} guruhi boʻyicha maslahatlar yoʻq 👍"},
    "hints_header": {"ru": "Подсказки по группе {group}: {n}", "uz": "{group} guruhi boʻyicha maslahatlar: {n}"},
    "btn_close_hint": {"ru": "✓ Закрыть", "uz": "✓ Yopish"},
    "hint_closed": {"ru": "✓ Закрыто", "uz": "✓ Yopildi"},
    "new_hints": {
        "ru": "💡 Новых подсказок: {n} — откройте журнал группы → «Подсказки».",
        "uz": "💡 Yangi maslahatlar: {n} — guruh jurnalini oching → «Maslahatlar».",
    },
    "btn_stations": {"ru": "🗺 Станции", "uz": "🗺 Bosqichlar"},
    "btn_back": {"ru": "⬅️ Назад", "uz": "⬅️ Orqaga"},
    "btn_close": {"ru": "✖️ Закрыть", "uz": "✖️ Yopish"},
    "btn_yes_move": {"ru": "✅ Да, перевести", "uz": "✅ Ha, oʻtkazish"},
    "stations_head": {
        "ru": "Станции группы {group}. Сейчас группа на станции: {stage}.\n"
              "Нажмите на ученика, чтобы перевести его на другую станцию, или переведите всю группу.",
        "uz": "{group} guruhi bosqichlari. Hozir guruh bosqichi: {stage}.\n"
              "Oʻquvchini boshqa bosqichga oʻtkazish uchun ustiga bosing yoki butun guruhni oʻtkazing.",
    },
    "stations_whole": {"ru": "👥 Вся группа → другая станция", "uz": "👥 Butun guruh → boshqa bosqich"},
    "stations_pick_group": {"ru": "На какую станцию перевести группу {group}?",
                            "uz": "{group} guruhini qaysi bosqichga oʻtkazamiz?"},
    "stations_pick_student": {"ru": "{name} сейчас на станции {stage}. На какую перевести?",
                              "uz": "{name} hozir {stage} bosqichida. Qaysi bosqichga oʻtkazamiz?"},
    "stations_confirm_group": {
        "ru": "Перевести группу {group} со станции {old} на {new}?\n"
              "Переведутся ученики, которые сейчас на станции {old}: {n}.\n"
              "Пропущенные станции не появятся на их карте. {exam}",
        "uz": "{group} guruhini {old} bosqichidan {new} bosqichiga oʻtkazamizmi?\n"
              "Hozir {old} bosqichidagi oʻquvchilar oʻtkaziladi: {n}.\n"
              "Oʻtkazib yuborilgan bosqichlar xaritada koʻrinmaydi. {exam}",
    },
    "stations_exam_note": {"ru": "Экзамены станции {new} — каждые 2 месяца, начиная с сегодняшнего дня.",
                           "uz": "{new} bosqichi imtihonlari — bugundan boshlab har 2 oyda."},
    "stations_confirm_student": {
        "ru": "Перевести {name} со станции {old} на {new}? Пропущенные станции не появятся на карте.",
        "uz": "{name}ni {old} bosqichidan {new} bosqichiga oʻtkazamizmi? Oʻtkazib yuborilgan bosqichlar xaritada koʻrinmaydi.",
    },
    "stations_done_group": {"ru": "Готово: группа {group} теперь на станции {new}, переведено учеников: {n}.",
                            "uz": "Tayyor: {group} guruhi endi {new} bosqichida, oʻtkazilgan oʻquvchilar: {n}."},
    "stations_done_student": {"ru": "Готово: {name} теперь на станции {new}.",
                              "uz": "Tayyor: {name} endi {new} bosqichida."},
    "stations_none": {"ru": "У предмета этой группы нет карты станций.",
                      "uz": "Bu guruh fani uchun bosqichlar xaritasi yoʻq."},
    "btn_refresh": {"ru": "🔄 Обновить", "uz": "🔄 Yangilash"},
    "hub_placeholder": {"ru": "Откройте журнал группы кнопкой ниже", "uz": "Guruh jurnalini pastdagi tugma bilan oching"},
    "hub_hello": {
        "ru": "Здравствуйте, {name}.\n\n"
              "В этом боте ведётся журнал ваших групп: недельные отчёты, оценки навыков, темы, "
              "экзамены и карточки для родителей.\n\n"
              "Чтобы открыть журнал, нажмите кнопку с названием группы под строкой ввода. "
              "Если кнопок не видно, нажмите значок клавиатуры справа в строке ввода.",
        "uz": "Assalomu alaykum, {name}.\n\n"
              "Ushbu botda guruhlaringiz jurnali yuritiladi: haftalik hisobotlar, koʻnikmalar bahosi, "
              "mavzular, imtihonlar va ota-onalar uchun kartalar.\n\n"
              "Jurnalni ochish uchun yozish maydoni ostidagi guruh nomi yozilgan tugmani bosing. "
              "Tugmalar koʻrinmasa, yozish maydonining oʻng tomonidagi klaviatura belgisini bosing.",
    },
    "hub_refreshed": {"ru": "Кнопки обновлены.", "uz": "Tugmalar yangilandi."},
    "hints_closed_n": {"ru": "Закрыто подсказок: {n}.", "uz": "Yopilgan maslahatlar: {n}."},
    "reminder": {
        "ru": "⏰ Напоминание: нет недельного отчёта за неделю {week}.",
        "uz": "⏰ Eslatma: {week} haftasi uchun haftalik hisobot yoʻq.",
    },
    "reminder_group": {"ru": "{group}: {names} ({k} из {total})", "uz": "{group}: {names} ({total} tadan {k})"},
    "export_caption": {"ru": "Отчёты группы {group} за эту и прошлую неделю (Excel).",
                       "uz": "{group} guruhining shu va oʻtgan hafta hisobotlari (Excel)."},
    "not_your_group": {
        "ru": "Эта группа вам не назначена.",
        "uz": "Bu guruh sizga biriktirilmagan.",
    },
    "btn_other_group": {"ru": "🔁 Другая группа", "uz": "🔁 Boshqa guruh"},
    "press_button": {
        "ru": "Нажмите /start, чтобы выбрать группу.",
        "uz": "Guruhni tanlash uchun /start bosing.",
    },

    # ---------------------------------------------------------------- версия 3: домашние задания
    "hw_saved": {
        "ru": "Сохранено: домашнее задание группе {group}. Сообщение получили учеников: {n} (подключённые к боту).",
        "uz": "Saqlandi: {group} guruhiga uy vazifasi. Xabarni olgan oʻquvchilar: {n} (botga ulanganlar).",
    },
    "hw_closed": {"ru": "Задание группы {group} закрыто.", "uz": "{group} guruhining vazifasi yopildi."},
    "hw_due": {"ru": " Срок — {d}.", "uz": " Muddat — {d}."},
    "hw_new": {
        "ru": "Новое домашнее задание ({group}):\n{text}{due}\n\nОтметить выполнение можно в кабинете.",
        "uz": "Yangi uy vazifasi ({group}):\n{text}{due}\n\nBajarilganini kabinetda belgilash mumkin.",
    },
    "err_hw_text": {"ru": "текст задания — от 1 до 300 знаков.", "uz": "vazifa matni — 1 dan 300 belgigacha."},
    "err_hw_due": {"ru": "срок — от сегодняшнего дня и не дальше 60 дней.",
                   "uz": "muddat — bugundan boshlab va 60 kundan oshmasin."},
    "err_hw_full": {"ru": "у группы уже 12 открытых заданий — закройте старые.",
                    "uz": "guruhda 12 ta ochiq vazifa bor — eskilarini yoping."},

    # ---------------------------------------------------------------- версия 3: ученики группы
    "err_student_name": {"ru": "имя и фамилия — от 3 до 60 знаков, без цифр.",
                         "uz": "ism va familiya — 3 dan 60 belgigacha, raqamsiz."},
    "err_student_exists": {"ru": "такой ученик уже есть в группе.", "uz": "bunday oʻquvchi guruhda allaqachon bor."},
    "err_students_off": {"ru": "кабинет ученика выключен руководителем.",
                         "uz": "oʻquvchi kabineti rahbar tomonidan oʻchirilgan."},
    "st_added": {"ru": "Сохранено: {name} добавлен(а) в группу {group}.",
                 "uz": "Saqlandi: {name} {group} guruhiga qoʻshildi."},
    "st_enrolled_existing": {
        "ru": "{name} уже есть в базе центра — записан(а) в группу {group}, история сохранена.",
        "uz": "{name} markaz bazasida bor — {group} guruhiga yozildi, tarix saqlandi.",
    },
    "st_edited": {"ru": "Сохранено: {name} (изменений: {n}).", "uz": "Saqlandi: {name} (oʻzgarishlar: {n})."},
    "st_removed": {"ru": "{name} больше не в группе {group}. История отчётов сохранена.",
                   "uz": "{name} endi {group} guruhida emas. Hisobotlar tarixi saqlandi."},
    "st_invite_made": {"ru": "Приглашение для {name} — в следующем сообщении.",
                       "uz": "{name} uchun taklif — keyingi xabarda."},
    "invite_text": {
        "ru": "Приглашение в кабинет ученика — {name}:\n{link}\n\n"
              "Перешлите эту ссылку ученику. Ссылка одноразовая и действует 14 дней. "
              "В кабинете ученик видит свою станцию, отчёты учителя, домашние задания и тесты.",
        "uz": "Oʻquvchi kabinetiga taklif — {name}:\n{link}\n\n"
              "Ushbu havolani oʻquvchiga yuboring. Havola bir martalik va 14 kun amal qiladi. "
              "Kabinetda oʻquvchi oʻz bosqichini, oʻqituvchi hisobotlarini, uy vazifalari va testlarni koʻradi.",
    },

    # ---------------------------------------------------------------- версия 3: кабинет ученика
    "btn_cabinet": {"ru": "Зайти в мини-приложение", "uz": "Mini-ilovaga kirish"},
    "student_placeholder": {"ru": "Откройте кабинет кнопкой ниже", "uz": "Kabinetni pastdagi tugma bilan oching"},
    "student_hello": {
        "ru": "Здравствуйте, {name}.\n\n"
              "Ваш кабинет открывается кнопкой «🎓 Кабинет» под строкой ввода: станция обучения, отчёты учителя, "
              "домашние задания и тесты. Если кнопки не видно, нажмите значок клавиатуры справа в строке ввода.",
        "uz": "Assalomu alaykum, {name}.\n\n"
              "Kabinetingiz yozish maydoni ostidagi «🎓 Kabinet» tugmasi bilan ochiladi: oʻqish bosqichi, "
              "oʻqituvchi hisobotlari, uy vazifalari va testlar. Tugma koʻrinmasa, yozish maydonining oʻng "
              "tomonidagi klaviatura belgisini bosing.",
    },
    "student_linked": {
        "ru": "Готово: кабинет подключён к ученику {name}.",
        "uz": "Tayyor: kabinet {name} oʻquvchisiga ulandi.",
    },
    "link_bad": {
        "ru": "Приглашение не подошло: оно уже использовано или устарело. Попросите у учителя новое.",
        "uz": "Taklif yaroqsiz: u ishlatilgan yoki muddati oʻtgan. Oʻqituvchidan yangisini soʻrang.",
    },
    "link_taken": {
        "ru": "Этот Telegram уже подключён к другому ученику ({name}). Если это ошибка, обратитесь к учителю.",
        "uz": "Bu Telegram boshqa oʻquvchiga ({name}) ulangan. Xato boʻlsa, oʻqituvchiga murojaat qiling.",
    },
    "link_off": {
        "ru": "Кабинет ученика сейчас выключен руководителем центра.",
        "uz": "Oʻquvchi kabineti hozir markaz rahbari tomonidan oʻchirilgan.",
    },
    "student_rejected": {
        "ru": "Не сохранено: данные кабинета устарели или повреждены. Нажмите «🔄 Обновить» и попробуйте снова.",
        "uz": "Saqlanmadi: kabinet maʼlumotlari eskirgan yoki buzilgan. «🔄 Yangilash» ni bosing va qayta urining.",
    },
    "student_saved_practice": {"ru": "Сохранено уроков практики: {n}, очков: +{xp}.",
                               "uz": "Saqlangan mashq darslari: {n}, ochko: +{xp}."},
    "student_cap": {"ru": "Дневной предел — {cap} очков; завтра можно снова.",
                    "uz": "Kunlik chegara — {cap} ochko; ertaga yana mumkin."},
    "student_saved_hw": {"ru": "Отмечено выполненных заданий: {n}.", "uz": "Bajarilgan deb belgilangan vazifalar: {n}."},
    "student_rank_line": {"ru": "Ранг {rank} · {xp} очков.", "uz": "Daraja {rank} · {xp} ochko."},
    "student_no_groups": {
        "ru": "Вы пока не записаны ни в одну группу. Обратитесь к учителю.",
        "uz": "Siz hali birorta guruhga yozilmagansiz. Oʻqituvchiga murojaat qiling.",
    },
    "api_cards_sent": {"ru": "Карточки готовятся — бот пришлёт их в чат. Перешлите их родителям.",
                       "uz": "Kartalar tayyorlanmoqda — bot ularni chatga yuboradi. Ota-onalarga yuboring."},
    "api_export_sent": {"ru": "Excel с отчётами группы отправлен в чат с ботом.",
                        "uz": "Guruh hisobotlari Excel fayli bot bilan chatga yuborildi."},
    "hello_name": {"ru": "Здравствуйте, {name}.", "uz": "Assalomu alaykum, {name}."},
    "btn_open_app": {"ru": "Зайти в мини-приложение", "uz": "Mini-ilovaga kirish"},
    "btn_enter_app": {"ru": "Зайти в мини-приложение", "uz": "Mini-ilovaga kirish"},
    "btn_roles": {"ru": "Настроить роли", "uz": "Rollarni sozlash"},
    "classic_hint": {
        "ru": "Связь приложения с ботом сейчас не запущена, поэтому приложение открывается кнопкой внизу "
              "и закрывается после сохранения. Руководитель получил сообщение, что сделать.",
        "uz": "Ilova va bot aloqasi hozir ishga tushmagan, shuning uchun ilova pastdagi tugma bilan ochiladi "
              "va saqlagandan keyin yopiladi. Rahbar nima qilish kerakligi haqida xabar oldi.",
    },
    "menu_app": {"ru": "Приложение", "uz": "Ilova"},
    "open_app_hint": {
        "ru": "Всё — в мини-приложении. Его также открывает кнопка «Приложение» слева от строки ввода.",
        "uz": "Hammasi mini-ilovada. Uni yozish maydonining chap tomonidagi «Ilova» tugmasi ham ochadi.",
    },
    "student_press": {"ru": "Откройте приложение кнопкой «Зайти в мини-приложение» внизу.",
                      "uz": "Ilovani pastdagi «Mini-ilovaga kirish» tugmasi bilan oching."},
}


def t(key: str, lang: str = "ru", **kwargs) -> str:
    variants = TEXTS[key]
    text = variants.get(lang) or variants["ru"]
    return text.format(**kwargs) if kwargs else text


def all_variants(key: str) -> set[str]:
    return set(TEXTS[key].values())


# Описание бота в Telegram (видно до запуска бота). Бот ставит его сам при запуске, если описание
# пустое или осталось от прошлой версии, — текст, заданный владельцем в @BotFather, не трогается.
BOT_DESCRIPTION = {
    "ru": ("Служебный бот учебного центра. Учителя ведут в нём недельные отчёты, оценки навыков "
           "и темы учеников, готовят карточки для родителей.\n\n"
           "Доступ есть только у сотрудников центра. Если вы сотрудник, запустите бота: он покажет "
           "ваш Telegram ID, который нужно передать администратору."),
    "uz": ("Oʻquv markazining xizmat boti. Oʻqituvchilar unda haftalik hisobotlar, koʻnikmalar bahosi "
           "va oʻquvchilar mavzularini yuritadi, ota-onalar uchun kartalar tayyorlaydi.\n\n"
           "Botdan faqat markaz xodimlari foydalana oladi. Agar siz xodim boʻlsangiz, botni ishga tushiring: "
           "u Telegram ID raqamingizni koʻrsatadi, uni administratorga yuboring."),
}
BOT_SHORT_DESCRIPTION = {
    "ru": "Служебный бот учебного центра: отчёты об учениках и карточки для родителей.",
    "uz": "Oʻquv markazining xizmat boti: oʻquvchilar boʻyicha hisobotlar va ota-onalar uchun kartalar.",
}
# Тексты прошлой версии: если в Telegram стоят они, бот заменит их новыми
OLD_DESCRIPTIONS = {
    "SchoolBot — журнал учебного центра в Telegram.\n\n📝 Недельные отчёты за пару минут\n🎯 Навыки по 6 критериям и темы учеников\n💌 Карточки-отчёты для родителей\n💡 Подсказки, кому нужна помощь\n\nБот закрытый — только для учителей центра. Нажмите «Старт»: бот покажет ваш Telegram ID, передайте его владельцу центра.",
    "SchoolBot — oʻquv markazining Telegramdagi jurnali.\n\n📝 Haftalik hisobotlar bir necha daqiqada\n🎯 6 mezon boʻyicha koʻnikmalar va oʻquvchilar mavzulari\n💌 Ota-onalar uchun hisobot-kartalar\n💡 Kimga yordam kerakligi boʻyicha maslahatlar\n\nBot yopiq — faqat markaz oʻqituvchilari uchun. «Start»ni bosing: bot Telegram ID raqamingizni koʻrsatadi, uni markaz egasiga yuboring.",
    "Журнал учебного центра: недельные отчёты, навыки учеников и карточки для родителей.",
    "Oʻquv markazi jurnali: haftalik hisobotlar, oʻquvchilar koʻnikmalari va ota-onalar uchun kartalar.",
}
