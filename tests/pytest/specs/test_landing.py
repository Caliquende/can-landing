import pytest
from playwright.sync_api import expect

from tests.pytest.config import settings
from tests.pytest.data import landing_data
from tests.pytest.pages.landing_page import LandingPage


@pytest.mark.regression
@pytest.mark.smoke
def test_loads_page_and_renders_main_sections(page):
    landing_page = LandingPage(page)

    landing_page.goto()

    expect(page).to_have_title(landing_data.EXPECTED_TITLE)
    expect(landing_page.main).to_be_visible()

    for section_id in landing_data.MAIN_SECTIONS:
        expect(landing_page.section(section_id)).to_be_visible()


@pytest.mark.regression
@pytest.mark.smoke
def test_opens_in_english_by_default(page):
    landing_page = LandingPage(page)

    landing_page.goto()

    lang_en = landing_data.LANGUAGE["english"]
    expect(landing_page.html).to_have_attribute("lang", lang_en["code"])
    expect(landing_page.html).to_have_attribute("data-language", lang_en["code"])
    expect(landing_page.language_button("EN")).to_have_attribute("aria-pressed", "true")
    expect(landing_page.language_button("TR")).to_have_attribute("aria-pressed", "false")
    expect(page).to_have_title(lang_en["title"])


@pytest.mark.regression
@pytest.mark.smoke
def test_navigation_bar_anchors_point_to_existing_sections(page):
    landing_page = LandingPage(page)

    landing_page.goto()

    link_count = landing_page.nav_anchor_links.count()
    assert link_count > 0

    for index in range(link_count):
        href = landing_page.nav_anchor_links.nth(index).get_attribute("href")

        assert href
        expect(page.locator(href)).to_have_count(1)


@pytest.mark.regression
@pytest.mark.smoke
def test_switches_language_and_updates_visible_state(page):
    landing_page = LandingPage(page)

    landing_page.goto()
    landing_page.switch_language("TR")

    lang_tr = landing_data.LANGUAGE["turkish"]
    expect(landing_page.html).to_have_attribute("lang", lang_tr["code"])
    expect(landing_page.html).to_have_attribute("data-language", lang_tr["code"])
    expect(landing_page.language_button("TR")).to_have_attribute("aria-pressed", "true")
    expect(landing_page.language_button("EN")).to_have_attribute("aria-pressed", "false")
    expect(page).to_have_title(lang_tr["title"])
    expect(landing_page.meta_description).to_have_attribute(
        "content", lang_tr["description"]
    )
    expect(landing_page.heading(lang_tr["heading"])).to_be_visible()

    landing_page.switch_language("EN")

    lang_en = landing_data.LANGUAGE["english"]
    expect(landing_page.html).to_have_attribute("lang", lang_en["code"])
    expect(landing_page.language_button("EN")).to_have_attribute("aria-pressed", "true")
    expect(page).to_have_title(lang_en["title"])
    expect(landing_page.heading(lang_en["heading"])).to_be_visible()


@pytest.mark.regression
@pytest.mark.smoke
def test_key_contact_and_external_links_are_configured(
    page, email_regex, linkedin_regex, github_regex
):
    landing_page = LandingPage(page)

    landing_page.goto()

    expect(landing_page.link("Email")).to_have_attribute("href", email_regex)
    expect(landing_page.link("LinkedIn").last).to_have_attribute(
        "href", linkedin_regex
    )
    expect(landing_page.link("GitHub")).to_have_attribute("href", github_regex)

    for link_name in ["LinkedIn", "GitHub"]:
        link = landing_page.link(link_name).last

        expect(link).to_have_attribute("target", "_blank")
        expect(link).to_have_attribute("rel", "noreferrer")


@pytest.mark.regression
@pytest.mark.smoke
def test_cv_download_and_portrait_are_wired_up(page):
    landing_page = LandingPage(page)

    landing_page.goto()

    cv_link = landing_page.link("Download CV")
    expect(cv_link).to_have_attribute("href", landing_data.CV_FILE)
    expect(cv_link).to_have_attribute("download", landing_data.CV_DOWNLOAD_NAME)

    portrait = page.locator("img[alt='Hamdi Can Ernalbantoğulları']")
    expect(portrait).to_be_visible()
    expect(portrait).to_have_attribute("src", landing_data.PORTRAIT_FILE)


@pytest.mark.regression
@pytest.mark.smoke
def test_mobile_viewport_keeps_primary_content_and_controls_visible(page):
    landing_page = LandingPage(page)

    landing_page.set_viewport(settings.MOBILE_VIEWPORT)
    landing_page.goto()

    expect(landing_page.link("Can")).to_be_visible()
    expect(landing_page.language_button("TR")).to_be_visible()
    expect(landing_page.language_button("EN")).to_be_visible()
    expect(landing_page.navigation).to_be_visible()
    expect(landing_page.contact_section).to_be_visible()


@pytest.mark.regression
@pytest.mark.smoke
def test_portrait_is_hidden_on_mobile_and_visible_on_desktop(page):
    landing_page = LandingPage(page)

    landing_page.set_viewport(settings.MOBILE_VIEWPORT)
    landing_page.goto()

    expect(landing_page.portrait).not_to_be_visible()

    landing_page.set_viewport(settings.DESKTOP_VIEWPORT)
    landing_page.goto()

    expect(landing_page.portrait).to_be_visible()


@pytest.mark.regression
def test_metadata_updates_for_both_languages(page):
    landing_page = LandingPage(page)

    landing_page.goto()

    lang_en = landing_data.LANGUAGE["english"]
    expect(landing_page.meta_description).to_have_attribute(
        "content", lang_en["description"]
    )
    expect(landing_page.og_title).to_have_attribute("content", lang_en["title"])
    expect(landing_page.og_description).to_have_attribute(
        "content", lang_en["description"]
    )
    expect(landing_page.og_image).to_have_attribute(
        "content", landing_data.OG_IMAGE
    )

    landing_page.switch_language("TR")

    lang_tr = landing_data.LANGUAGE["turkish"]
    expect(landing_page.meta_description).to_have_attribute(
        "content", lang_tr["description"]
    )
    expect(landing_page.og_title).to_have_attribute("content", lang_tr["title"])
    expect(landing_page.og_description).to_have_attribute(
        "content", lang_tr["description"]
    )


@pytest.mark.regression
def test_translated_elements_do_not_render_empty_after_language_switches(page):
    landing_page = LandingPage(page)

    landing_page.goto()

    for language in ["TR", "EN"]:
        landing_page.switch_language(language)
        empty_count = page.locator("[data-i18n]").evaluate_all(
            "(elements) => elements.filter((element) => !element.textContent.trim()).length"
        )

        assert empty_count == 0


@pytest.mark.regression
def test_accessibility_landmarks_and_labels_follow_language(page):
    landing_page = LandingPage(page)

    landing_page.goto()

    skip = page.get_by_role("link", name="Skip to content")
    expect(skip).to_have_attribute("href", "#main")
    expect(page.get_by_role("navigation", name="Primary navigation")).to_be_visible()
    expect(page.get_by_label("Language selection")).to_be_visible()

    landing_page.switch_language("TR")

    skip_tr = page.get_by_role("link", name="İçeriğe geç")
    expect(skip_tr).to_have_attribute("href", "#main")
    expect(page.get_by_role("navigation", name="Birincil navigasyon")).to_be_visible()
    expect(page.get_by_label("Dil seçimi")).to_be_visible()


@pytest.mark.regression
def test_project_cards_keep_expected_public_project_titles(page):
    landing_page = LandingPage(page)

    landing_page.goto()

    for project_title in landing_data.PROJECT_TITLES:
        expect(page.get_by_text(project_title, exact=True)).to_be_visible()


@pytest.mark.regression
def test_reference_note_is_visible_in_both_languages(page):
    landing_page = LandingPage(page)

    landing_page.goto()

    expect(
        page.get_by_text(landing_data.REFERENCE_NOTES["english"])
    ).to_be_visible()

    landing_page.switch_language("TR")

    expect(
        page.get_by_text(landing_data.REFERENCE_NOTES["turkish"])
    ).to_be_visible()


@pytest.mark.regression
def test_tested_page_note_is_visible_in_both_languages(page):
    landing_page = LandingPage(page)

    landing_page.goto()

    expect(page.get_by_text("$ pytest --all")).to_be_visible()
    expect(page.get_by_text(landing_data.QA_NOTES["english"])).to_be_visible()

    landing_page.switch_language("TR")

    expect(page.get_by_text(landing_data.QA_NOTES["turkish"])).to_be_visible()


@pytest.mark.regression
def test_static_assets_exist_on_disk(page):
    landing_page = LandingPage(page)

    landing_page.goto()

    for asset_path in landing_data.PAGE_ASSETS:
        asset_file = settings.ROOT_DIR / asset_path

        assert asset_file.is_file()
        assert asset_file.stat().st_size > 0


@pytest.mark.regression
def test_external_links_use_expected_blank_target_policy(page):
    landing_page = LandingPage(page)

    landing_page.goto()

    external_links = page.locator("a[target='_blank']")
    link_count = external_links.count()

    assert link_count >= landing_data.MIN_EXTERNAL_LINKS

    for index in range(link_count):
        expect(external_links.nth(index)).to_have_attribute("rel", "noreferrer")


@pytest.mark.regression
def test_tablet_viewport_keeps_primary_content_visible(page):
    landing_page = LandingPage(page)

    landing_page.set_viewport(settings.TABLET_VIEWPORT)
    landing_page.goto()

    expect(landing_page.navigation).to_be_visible()
    expect(landing_page.main).to_be_visible()
    expect(landing_page.contact_section).to_be_visible()


@pytest.mark.regression
@pytest.mark.smoke
def test_turkish_page_opens_in_turkish_with_seo_tags(page):
    page.goto(settings.TR_URL)

    expect(page.locator("html")).to_have_attribute("lang", "tr")
    expect(page).to_have_title(landing_data.LANGUAGE["turkish"]["title"])
    expect(page.locator("link[rel=canonical]")).to_have_attribute("href", "https://can.is-a.dev/tr")
    expect(page.locator("link[hreflang=tr]")).to_have_attribute("href", "https://can.is-a.dev/tr")
    expect(page.locator("link[hreflang=en]")).to_have_attribute("href", "https://can.is-a.dev/")
    expect(page.locator("link[hreflang=x-default]")).to_have_attribute("href", "https://can.is-a.dev/")
    expect(page.locator("img[src='assets/can.png']")).to_have_count(1)


@pytest.mark.regression
def test_english_page_canonical_and_hreflang(page):
    page.goto(settings.BASE_URL)

    expect(page.locator("link[rel=canonical]")).to_have_attribute("href", "https://can.is-a.dev/")
    expect(page.locator("link[hreflang=tr]")).to_have_attribute("href", "https://can.is-a.dev/tr")


@pytest.mark.regression
@pytest.mark.smoke
def test_tc_labels_show_test_case_popup_on_hover_in_both_languages(page):
    landing_page = LandingPage(page)

    landing_page.goto()
    for tc_id, expected_title in landing_data.TC_TOOLTIPS["english"].items():
        tooltip = landing_page.tc_tooltip(tc_id)
        expect(tooltip).not_to_be_visible()
        landing_page.tc_trigger(tc_id).hover()
        expect(tooltip).to_be_visible()
        expect(tooltip).to_contain_text(expected_title)

    page.goto(settings.TR_URL)
    for tc_id, expected_title in landing_data.TC_TOOLTIPS["turkish"].items():
        tooltip = landing_page.tc_tooltip(tc_id)
        expect(tooltip).not_to_be_visible()
        landing_page.tc_trigger(tc_id).hover()
        expect(tooltip).to_be_visible()
        expect(tooltip).to_contain_text(expected_title)
