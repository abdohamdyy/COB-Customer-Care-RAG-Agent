"""
Mock data file in Egyptian Arabic for the RAG system.
Contains all types of data needed by the system for testing and development.
"""

from __future__ import annotations

from typing import Any, Dict, List

# ============================================================================
# Knowledge Base Documents
# ============================================================================

KB_DOCUMENTS_MOCK = [
    {
        "id": "cob_overview_1",
        "title": "معلومات عن كوب",
        "category": "company",
        "content": (
            "كوب هي شركة رعاية صحية متعددة التخصصات بتقدم خدمات في عيادات "
            "الجلدية والأسنان والباطنة والأطفال وكذا. كوب بتتميز بالتركيز على "
            "راحة العميل، أوقات الانتظار القصيرة، والتواصل الواضح بالعربي والإنجليزي."
        ),
    },
    {
        "id": "cob_contact_1",
        "title": "قنوات التواصل مع كوب",
        "category": "company",
        "content": (
            "العملاء ممكن يتواصلوا مع كوب عن طريق التليفون، الواتساب، الإيميل، "
            "أو من خلال البوابة الإلكترونية. مركز الاتصال الرئيسي شغال من 9 صباحاً "
            "لـ 9 مساءً بتوقيت مصر، من السبت للخميس. للحالات الطبية الطارئة، "
            "العملاء لازم يتصلوا مباشرة على الخط الساخن للطوارئ."
        ),
    },
    {
        "id": "clinic_dermatology_1",
        "title": "مواعيد عمل عيادة الجلدية",
        "category": "clinic_dermatology",
        "content": (
            "عيادة الجلدية في كوب العيادة الرئيسية بتفتح من السبت للخميس، "
            "من 10 الصبح لـ 6 المساء. العيادة بتقدم خدمات زي استشارات البشرة، "
            "علاج حب الشباب، جلسات الليزر، والكشف المتابعة. لازم الحجز مسبقاً "
            "لجميع الإجراءات."
        ),
    },
    {
        "id": "clinic_dentistry_1",
        "title": "مواعيد عمل عيادة الأسنان",
        "category": "clinic_dentistry",
        "content": (
            "عيادة الأسنان في كوب العيادة الرئيسية بتفتح من السبت للخميس، "
            "من 11 الصبح لـ 7 المساء. الخدمات بتشمل الكشف الدوري، التنظيف، "
            "الحشو، تجميل الأسنان، وتقويم الأسنان. المرضى لازم يوصلوا قبل "
            "الموعد بربع ساعة."
        ),
    },
    {
        "id": "clinic_internal_medicine_1",
        "title": "مواعيد عمل عيادة الباطنة",
        "category": "clinic_internal_medicine",
        "content": (
            "عيادة الباطنة في كوب العيادة الرئيسية بتفتح من السبت للخميس، "
            "من 9 الصبح لـ 5 المساء. العيادة بتقدم خدمات الكشف العام، "
            "متابعة الأمراض المزمنة زي السكر والضغط، والفحوصات الدورية. "
            "لازم الحجز مسبقاً."
        ),
    },
    {
        "id": "clinic_pediatrics_1",
        "title": "مواعيد عمل عيادة الأطفال",
        "category": "clinic_pediatrics",
        "content": (
            "عيادة الأطفال في كوب العيادة الرئيسية بتفتح من السبت للخميس، "
            "من 10 الصبح لـ 6 المساء. العيادة بتقدم خدمات الكشف للأطفال، "
            "التطعيمات، ومتابعة النمو والتطور. متاح الحجز المسبق والحالات "
            "الطارئة حسب التوفر."
        ),
    },
    {
        "id": "policy_cancellation_1",
        "title": "سياسة إلغاء المواعيد",
        "category": "policy",
        "content": (
            "العملاء ممكن يلغوا أو يؤجلوا المواعيد لحد 4 ساعات قبل الوقت المحدد "
            "بدون أي رسوم. الإلغاء المتأخر ممكن ينتج عنه رسوم إلغاء بسيطة. "
            "عدم الحضور المتكرر ممكن يؤدي لقيود على الحجوزات المستقبلية. "
            "للإلغاء، العملاء ممكن يتصلوا بمركز الاتصال أو يستخدموا البوابة الإلكترونية."
        ),
    },
    {
        "id": "policy_privacy_1",
        "title": "سياسة الخصوصية",
        "category": "policy",
        "content": (
            "كوب بتحمي بيانات المرضى حسب القوانين المحلية وأفضل الممارسات في "
            "القطاع. المعلومات الشخصية والطبية بتتخزن بأمان وبتتشارك بس مع "
            "الموظفين المصرح لهم. العملاء ممكن يطلبوا نسخة من سجلاتهم أو "
            "يطلبوا التصحيحات من خلال فريق خدمة العملاء."
        ),
    },
    {
        "id": "faq_appointments_1",
        "title": "أسئلة شائعة: حجز المواعيد",
        "category": "faq",
        "content": (
            "عشان تحجز موعد في كوب، العملاء ممكن يتصلوا بمركز الاتصال الرئيسي، "
            "يستخدموا تطبيق كوب للموبايل، أو يتحدثوا مع المساعد الذكي لكوب. "
            "المساعد هيسأل عن نوع العيادة، التاريخ والوقت المفضل، وبيانات التواصل. "
            "رسالة تأكيد هتتبعت لما الحجز يكتمل."
        ),
    },
    {
        "id": "faq_payments_1",
        "title": "أسئلة شائعة: الدفع والتأمين",
        "category": "faq",
        "content": (
            "كوب بتقبل الكاش، الكريدت كارد، وعدة شركات تأمين. بعض الخدمات ممكن "
            "تحتاج موافقة مسبقة من شركة التأمين. المرضى لازم يجيبوا معاهم "
            "كارت التأمين وبطاقة الهوية صحيحة يوم الموعد."
        ),
    },
    {
        "id": "clinic_locations_1",
        "title": "أماكن عيادات كوب",
        "category": "locations",
        "content": (
            "كوب حالياً بتشغل عيادتين رئيسيتين: كوب العيادة الرئيسية في وسط البلد "
            "وكوب عيادة الشرق في منطقة الشرق. خدمات الجلدية والأسنان متوفرة في "
            "الاتنين. المساعد ممكن يقترح موقع افتراضي لو العميل ما حددش موقع معين."
        ),
    },
    {
        "id": "service_emergency_1",
        "title": "الخدمات الطارئة",
        "category": "services",
        "content": (
            "للحالات الطارئة، كوب بتقدم خدمة استجابة سريعة عبر الخط الساخن. "
            "الخط الساخن شغال 24 ساعة، 7 أيام في الأسبوع. للحالات الحرجة، "
            "ممكن ننصح بنقل المريض للمستشفى مباشرة أو الاتصال بالإسعاف."
        ),
    },
    {
        "id": "service_lab_1",
        "title": "مختبر التحاليل",
        "category": "services",
        "content": (
            "كوب عندها مختبر تحاليل متكامل بيعمل جميع أنواع التحاليل الطبية "
            "زي تحاليل الدم، البول، والأشعات. المختبر شغال من السبت للخميس "
            "من 8 الصبح لـ 8 المساء. بعض التحاليل محتاجة صيام، فا لازم "
            "تتأكد من التعليمات قبل ما تيجي."
        ),
    },
]

# ============================================================================
# API Response Examples
# ============================================================================

API_RESPONSES_MOCK = [
    {
        "conversation_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
        "intent": "kb_query",
        "reply": "عيادة الجلدية في كوب العيادة الرئيسية بتفتح من السبت للخميس، من 10 الصبح لـ 6 المساء. العيادة بتقدم خدمات زي استشارات البشرة، علاج حب الشباب، وجلسات الليزر.",
        "tool_used": "kb_search",
        "appointment_info": {},
        "needs_human": False,
        "escalation_reason": None,
        "escalation_summary": None,
        "calendar_result": None,
    },
    {
        "conversation_id": "b2c3d4e5-f6a7-8901-bcde-f23456789012",
        "intent": "schedule_appointment",
        "reply": "تمام، فهمت إنك عايز تحجز موعد في عيادة الجلدية يوم الثلاثاء 15 يناير الساعة 3 عصراً. عايز اسمك ورقم تليفونك عشان أكمل الحجز.",
        "tool_used": "appointment_info_extraction",
        "appointment_info": {
            "service_type": "استشارة جلدية",
            "clinic": "كوب العيادة الرئيسية",
            "date": "2025-01-15",
            "time": "15:00",
            "patient_name": None,
            "contact": None,
            "notes": None,
        },
        "needs_human": False,
        "escalation_reason": None,
        "escalation_summary": None,
        "calendar_result": None,
    },
    {
        "conversation_id": "c3d4e5f6-a7b8-9012-cdef-345678901234",
        "intent": "schedule_appointment",
        "reply": "تمام! حجزتلك الموعد بنجاح. الموعد في عيادة الأسنان يوم الأربعاء 16 يناير الساعة 2 ظهراً في كوب العيادة الرئيسية. هتوصلك رسالة تأكيد على رقم التليفون اللي مديتهولي.",
        "tool_used": "calendar_booking",
        "appointment_info": {
            "service_type": "كشف أسنان",
            "clinic": "كوب العيادة الرئيسية",
            "date": "2025-01-16",
            "time": "14:00",
            "patient_name": "أحمد محمد",
            "contact": "01234567890",
            "notes": "تنظيف وفحص دوري",
        },
        "needs_human": False,
        "escalation_reason": None,
        "escalation_summary": None,
        "calendar_result": {
            "success": True,
            "event_id": "abc123def456",
            "html_link": "https://www.google.com/calendar/event?eid=abc123",
            "start": {"dateTime": "2025-01-16T14:00:00", "timeZone": "Africa/Cairo"},
            "end": {"dateTime": "2025-01-16T14:30:00", "timeZone": "Africa/Cairo"},
            "summary": "COB Appointment - كشف أسنان",
            "location": "كوب العيادة الرئيسية",
        },
    },
    {
        "conversation_id": "d4e5f6a7-b8c9-0123-def4-456789012345",
        "intent": "human_escalation",
        "reply": "آسف، أنا مش متأكد من المعلومة اللي عايزها. ممكن أحولك لوكيل بشري عشان يساعدك أكتر؟",
        "tool_used": "human_escalation",
        "appointment_info": {},
        "needs_human": True,
        "escalation_reason": "عدم القدرة على الإجابة على السؤال",
        "escalation_summary": "USER: عايز أعرف تفاصيل التأمين الطبي بتاع كوب\nASSISTANT: أنا ممكن أساعدك بمعلومات عن التأمين...\nUSER: عايز أعرف هل التأمين بتاعي هيغطي عملية الليزك\nASSISTANT: للأسف المعلومات دي مش متوفرة في قاعدة البيانات...",
        "calendar_result": None,
    },
    {
        "conversation_id": "e5f6a7b8-c9d0-1234-ef56-567890123456",
        "intent": "small_talk",
        "reply": "أهلاً وسهلاً! أنا المساعد الذكي لكوب، بساعدك في أي استفسار عن خدماتنا أو حجز المواعيد. إزاي ممكن أخدمك النهاردة؟",
        "tool_used": None,
        "appointment_info": {},
        "needs_human": False,
        "escalation_reason": None,
        "escalation_summary": None,
        "calendar_result": None,
    },
    {
        "conversation_id": "f6a7b8c9-d0e1-2345-f678-678901234567",
        "intent": "kb_query",
        "reply": "كوب بتقبل الكاش، الكريدت كارد، وعدة شركات تأمين. بعض الخدمات ممكن تحتاج موافقة مسبقة من شركة التأمين. لازم تجيب معاك كارت التأمين وبطاقة الهوية يوم الموعد.",
        "tool_used": "kb_search",
        "appointment_info": {},
        "needs_human": False,
        "escalation_reason": None,
        "escalation_summary": None,
        "calendar_result": None,
    },
]

# ============================================================================
# Appointment Info Examples
# ============================================================================

APPOINTMENT_INFO_MOCK = [
    {
        "service_type": "استشارة جلدية",
        "clinic": "كوب العيادة الرئيسية",
        "date": "2025-01-20",
        "time": "11:00",
        "patient_name": "سارة أحمد",
        "contact": "01012345678",
        "notes": "مشكلة حب شباب",
    },
    {
        "service_type": "كشف أسنان",
        "clinic": "كوب عيادة الشرق",
        "date": "2025-01-22",
        "time": "16:00",
        "patient_name": "محمد علي",
        "contact": "01123456789",
        "notes": "تنظيف وفحص دوري",
    },
    {
        "service_type": "كشف باطنة",
        "clinic": "كوب العيادة الرئيسية",
        "date": "2025-01-25",
        "time": "10:00",
        "patient_name": "فاطمة إبراهيم",
        "contact": "fatma@example.com",
        "notes": "متابعة ضغط الدم",
    },
    {
        "service_type": "كشف أطفال",
        "clinic": "كوب العيادة الرئيسية",
        "date": "2025-01-18",
        "time": "14:00",
        "patient_name": "يوسف محمود",
        "contact": "01234567890",
        "notes": "تطعيم سنوي",
    },
    {
        "service_type": None,
        "clinic": None,
        "date": None,
        "time": None,
        "patient_name": None,
        "contact": None,
        "notes": None,
    },
]

# ============================================================================
# Calendar Result Examples
# ============================================================================

CALENDAR_RESULT_MOCK = [
    {
        "success": True,
        "event_id": "event_123_abc",
        "html_link": "https://www.google.com/calendar/event?eid=event123",
        "start": {
            "dateTime": "2025-01-20T11:00:00",
            "timeZone": "Africa/Cairo",
        },
        "end": {
            "dateTime": "2025-01-20T11:30:00",
            "timeZone": "Africa/Cairo",
        },
        "summary": "COB Appointment - استشارة جلدية",
        "location": "كوب العيادة الرئيسية",
    },
    {
        "success": True,
        "event_id": "event_456_def",
        "html_link": "https://www.google.com/calendar/event?eid=event456",
        "start": {
            "dateTime": "2025-01-22T16:00:00",
            "timeZone": "Africa/Cairo",
        },
        "end": {
            "dateTime": "2025-01-22T16:30:00",
            "timeZone": "Africa/Cairo",
        },
        "summary": "COB Appointment - كشف أسنان",
        "location": "كوب عيادة الشرق",
    },
    {
        "success": False,
        "error": "INVALID_DATETIME",
        "message": "Appointment date or time is missing or invalid.",
    },
]

# ============================================================================
# Escalation Reasons Examples
# ============================================================================

ESCALATION_REASONS_MOCK = [
    "عدم القدرة على الإجابة على السؤال",
    "العميل طلب التحدث مع وكيل بشري صراحة",
    "مشكلة تقنية في النظام",
    "حالة معقدة تحتاج تدخل بشري",
    "العميل غير راضٍ عن الخدمة",
    "سؤال خارج نطاق قاعدة المعرفة",
]

# ============================================================================
# Escalation Summaries Examples
# ============================================================================

ESCALATION_SUMMARIES_MOCK = [
    "USER: عايز أعرف تفاصيل التأمين الطبي بتاع كوب\nASSISTANT: أنا ممكن أساعدك بمعلومات عن التأمين...\nUSER: عايز أعرف هل التأمين بتاعي هيغطي عملية الليزك\nASSISTANT: للأسف المعلومات دي مش متوفرة في قاعدة البيانات...",
    "USER: عايز أحجز موعد\nASSISTANT: تمام، إيه نوع العيادة اللي عايزها؟\nUSER: عيادة الجلدية\nASSISTANT: إيه التاريخ المفضل ليك؟\nUSER: مش عارف، ممكن تتكلم معي إنسان؟",
    "USER: عندي مشكلة في الحجز السابق\nASSISTANT: ممكن تفهمني المشكلة أكتر؟\nUSER: الحجز اتلغى بدون ما أعرف\nASSISTANT: أنا آسف للازعاج...",
]

# ============================================================================
# Conversation IDs Examples
# ============================================================================

CONVERSATION_IDS_MOCK = [
    "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
    "b2c3d4e5-f6a7-8901-bcde-f23456789012",
    "c3d4e5f6-a7b8-9012-cdef-345678901234",
    "d4e5f6a7-b8c9-0123-def4-456789012345",
    "e5f6a7b8-c9d0-1234-ef56-567890123456",
    "f6a7b8c9-d0e1-2345-f678-678901234567",
]

# ============================================================================
# Intents Examples
# ============================================================================

INTENTS_MOCK = [
    "kb_query",
    "schedule_appointment",
    "human_escalation",
    "small_talk",
    "unknown",
]

# ============================================================================
# Tools Used Examples
# ============================================================================

TOOLS_USED_MOCK = [
    "kb_search",
    "appointment_info_extraction",
    "calendar_booking",
    "human_escalation",
    None,
]

# ============================================================================
# Replies Examples (in Egyptian Arabic)
# ============================================================================

REPLIES_MOCK = [
    "أهلاً وسهلاً! أنا المساعد الذكي لكوب، بساعدك في أي استفسار عن خدماتنا أو حجز المواعيد.",
    "عيادة الجلدية في كوب العيادة الرئيسية بتفتح من السبت للخميس، من 10 الصبح لـ 6 المساء.",
    "تمام، فهمت إنك عايز تحجز موعد في عيادة الأسنان. إيه التاريخ والوقت المفضل ليك؟",
    "تمام! حجزتلك الموعد بنجاح. الموعد في عيادة الجلدية يوم الثلاثاء 15 يناير الساعة 3 عصراً.",
    "كوب بتقبل الكاش، الكريدت كارد، وعدة شركات تأمين.",
    "العملاء ممكن يلغوا أو يؤجلوا المواعيد لحد 4 ساعات قبل الوقت المحدد بدون أي رسوم.",
    "آسف، أنا مش متأكد من المعلومة اللي عايزها. ممكن أحولك لوكيل بشري عشان يساعدك أكتر؟",
    "أنا لست متأكدًا من مواعيد عمل عيادة الجلدية بالتحديد، حيث أن هذه التفاصيل غير متوفرة في قاعدة البيانات الحالية.",
    "من فضلك وضّح نوع الخدمة المطلوبة، اليوم والوقت المفضل، واسمك ووسيلة التواصل.",
    "تمام، عايز اسمك ورقم تليفونك عشان أكمل الحجز.",
]

# ============================================================================
# KB Search Results Examples
# ============================================================================

KB_SEARCH_RESULTS_MOCK = [
    {
        "id": "clinic_dermatology_1",
        "title": "مواعيد عمل عيادة الجلدية",
        "category": "clinic_dermatology",
        "content": "عيادة الجلدية في كوب العيادة الرئيسية بتفتح من السبت للخميس، من 10 الصبح لـ 6 المساء...",
        "score": 0.95,
    },
    {
        "id": "faq_appointments_1",
        "title": "أسئلة شائعة: حجز المواعيد",
        "category": "faq",
        "content": "عشان تحجز موعد في كوب، العملاء ممكن يتصلوا بمركز الاتصال الرئيسي...",
        "score": 0.87,
    },
    {
        "id": "policy_cancellation_1",
        "title": "سياسة إلغاء المواعيد",
        "category": "policy",
        "content": "العملاء ممكن يلغوا أو يؤجلوا المواعيد لحد 4 ساعات قبل الوقت المحدد...",
        "score": 0.82,
    },
]

# ============================================================================
# Helper functions to get random mock data
# ============================================================================

def get_random_api_response() -> Dict[str, Any]:
    """Returns a random API response from the mock data"""
    import random
    return random.choice(API_RESPONSES_MOCK)


def get_random_appointment_info() -> Dict[str, Any]:
    """Returns random appointment information from the mock data"""
    import random
    return random.choice(APPOINTMENT_INFO_MOCK)


def get_random_kb_document() -> Dict[str, Any]:
    """Returns a random knowledge base document from the mock data"""
    import random
    return random.choice(KB_DOCUMENTS_MOCK)


def get_all_kb_documents() -> List[Dict[str, Any]]:
    """Returns all knowledge base documents"""
    return KB_DOCUMENTS_MOCK

