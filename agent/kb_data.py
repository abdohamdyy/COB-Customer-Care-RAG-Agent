"""
Synthetic knowledge base for COB company.

This module defines in-memory documents that describe COB services, clinics,
and policies. The vector store will index these documents for RAG-style
retrieval.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from typing import List


logger = logging.getLogger(__name__)


@dataclass
class KBDocument:
    """
    Represents a single knowledge base document.

    The content is written in natural language (Arabic / English) and is used
    by the vector store to perform semantic search.
    """

    id: str
    title: str
    category: str
    content: str


def _build_kb_documents() -> List[KBDocument]:
    """
    Build a synthetic list of knowledge base documents for COB.

    This data is completely synthetic and intended for demo purposes only.
    All content is in Egyptian Arabic.
    """

    logger.info("Building synthetic KB documents for COB (in Egyptian Arabic).")

    docs: List[KBDocument] = [
        KBDocument(
            id="cob_overview_1",
            title="معلومات عن كوب",
            category="company",
            content=(
                "كوب هي شركة رعاية صحية متعددة التخصصات بتقدم خدمات في عيادات "
                "الجلدية والأسنان والباطنة والأطفال وكذا. كوب بتتميز بالتركيز على "
                "راحة العميل، أوقات الانتظار القصيرة، والتواصل الواضح بالعربي والإنجليزي."
            ),
        ),
        KBDocument(
            id="cob_contact_1",
            title="قنوات التواصل مع كوب",
            category="company",
            content=(
                "العملاء ممكن يتواصلوا مع كوب عن طريق التليفون، الواتساب، الإيميل، "
                "أو من خلال البوابة الإلكترونية. مركز الاتصال الرئيسي شغال من 9 صباحاً "
                "لـ 9 مساءً بتوقيت مصر، من السبت للخميس. للحالات الطبية الطارئة، "
                "العملاء لازم يتصلوا مباشرة على الخط الساخن للطوارئ."
            ),
        ),
        KBDocument(
            id="clinic_dermatology_1",
            title="مواعيد عمل عيادة الجلدية",
            category="clinic_dermatology",
            content=(
                "عيادة الجلدية في كوب العيادة الرئيسية بتفتح من السبت للخميس، "
                "من 10 الصبح لـ 6 المساء. العيادة بتقدم خدمات زي استشارات البشرة، "
                "علاج حب الشباب، جلسات الليزر، والكشف المتابعة. لازم الحجز مسبقاً "
                "لجميع الإجراءات."
            ),
        ),
        KBDocument(
            id="clinic_dentistry_1",
            title="مواعيد عمل عيادة الأسنان",
            category="clinic_dentistry",
            content=(
                "عيادة الأسنان في كوب العيادة الرئيسية بتفتح من السبت للخميس، "
                "من 11 الصبح لـ 7 المساء. الخدمات بتشمل الكشف الدوري، التنظيف، "
                "الحشو، تجميل الأسنان، وتقويم الأسنان. المرضى لازم يوصلوا قبل "
                "الموعد بربع ساعة."
            ),
        ),
        KBDocument(
            id="clinic_internal_medicine_1",
            title="مواعيد عمل عيادة الباطنة",
            category="clinic_internal_medicine",
            content=(
                "عيادة الباطنة في كوب العيادة الرئيسية بتفتح من السبت للخميس، "
                "من 9 الصبح لـ 5 المساء. العيادة بتقدم خدمات الكشف العام، "
                "متابعة الأمراض المزمنة زي السكر والضغط، والفحوصات الدورية. "
                "لازم الحجز مسبقاً."
            ),
        ),
        KBDocument(
            id="clinic_pediatrics_1",
            title="مواعيد عمل عيادة الأطفال",
            category="clinic_pediatrics",
            content=(
                "عيادة الأطفال في كوب العيادة الرئيسية بتفتح من السبت للخميس، "
                "من 10 الصبح لـ 6 المساء. العيادة بتقدم خدمات الكشف للأطفال، "
                "التطعيمات، ومتابعة النمو والتطور. متاح الحجز المسبق والحالات "
                "الطارئة حسب التوفر."
            ),
        ),
        KBDocument(
            id="policy_cancellation_1",
            title="سياسة إلغاء المواعيد",
            category="policy",
            content=(
                "العملاء ممكن يلغوا أو يؤجلوا المواعيد لحد 4 ساعات قبل الوقت المحدد "
                "بدون أي رسوم. الإلغاء المتأخر ممكن ينتج عنه رسوم إلغاء بسيطة. "
                "عدم الحضور المتكرر ممكن يؤدي لقيود على الحجوزات المستقبلية. "
                "للإلغاء، العملاء ممكن يتصلوا بمركز الاتصال أو يستخدموا البوابة الإلكترونية."
            ),
        ),
        KBDocument(
            id="policy_privacy_1",
            title="سياسة الخصوصية",
            category="policy",
            content=(
                "كوب بتحمي بيانات المرضى حسب القوانين المحلية وأفضل الممارسات في "
                "القطاع. المعلومات الشخصية والطبية بتتخزن بأمان وبتتشارك بس مع "
                "الموظفين المصرح لهم. العملاء ممكن يطلبوا نسخة من سجلاتهم أو "
                "يطلبوا التصحيحات من خلال فريق خدمة العملاء."
            ),
        ),
        KBDocument(
            id="faq_appointments_1",
            title="أسئلة شائعة: حجز المواعيد",
            category="faq",
            content=(
                "عشان تحجز موعد في كوب، العملاء ممكن يتصلوا بمركز الاتصال الرئيسي، "
                "يستخدموا تطبيق كوب للموبايل، أو يتحدثوا مع المساعد الذكي لكوب. "
                "المساعد هيسأل عن نوع العيادة، التاريخ والوقت المفضل، وبيانات التواصل. "
                "رسالة تأكيد هتتبعت لما الحجز يكتمل."
            ),
        ),
        KBDocument(
            id="faq_payments_1",
            title="أسئلة شائعة: الدفع والتأمين",
            category="faq",
            content=(
                "كوب بتقبل الكاش، الكريدت كارد، وعدة شركات تأمين. بعض الخدمات ممكن "
                "تحتاج موافقة مسبقة من شركة التأمين. المرضى لازم يجيبوا معاهم "
                "كارت التأمين وبطاقة الهوية صحيحة يوم الموعد."
            ),
        ),
        KBDocument(
            id="clinic_locations_1",
            title="أماكن عيادات كوب",
            category="locations",
            content=(
                "كوب حالياً بتشغل عيادتين رئيسيتين: كوب العيادة الرئيسية في وسط البلد "
                "وكوب عيادة الشرق في منطقة الشرق. خدمات الجلدية والأسنان متوفرة في "
                "الاتنين. المساعد ممكن يقترح موقع افتراضي لو العميل ما حددش موقع معين."
            ),
        ),
        KBDocument(
            id="service_emergency_1",
            title="الخدمات الطارئة",
            category="services",
            content=(
                "للحالات الطارئة، كوب بتقدم خدمة استجابة سريعة عبر الخط الساخن. "
                "الخط الساخن شغال 24 ساعة، 7 أيام في الأسبوع. للحالات الحرجة، "
                "ممكن ننصح بنقل المريض للمستشفى مباشرة أو الاتصال بالإسعاف."
            ),
        ),
        KBDocument(
            id="service_lab_1",
            title="مختبر التحاليل",
            category="services",
            content=(
                "كوب عندها مختبر تحاليل متكامل بيعمل جميع أنواع التحاليل الطبية "
                "زي تحاليل الدم، البول، والأشعات. المختبر شغال من السبت للخميس "
                "من 8 الصبح لـ 8 المساء. بعض التحاليل محتاجة صيام، فا لازم "
                "تتأكد من التعليمات قبل ما تيجي."
            ),
        ),
    ]

    logger.info("Synthetic KB documents created: %d", len(docs))
    return docs


KB_DOCUMENTS: List[KBDocument] = _build_kb_documents()


def get_kb_documents() -> List[KBDocument]:
    """
    Return the list of KB documents.

    This helper is used by the vector store to index and search documents.
    """

    return KB_DOCUMENTS


