from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from tests.selenium.config import settings
from tests.selenium.data import landing_data
from tests.selenium.pages.landing_page import LandingPage


def _wait_for_intro(driver, selector, timeout=5):
    """The hero fades in when the page loads; wait until that animation settles."""
    WebDriverWait(driver, timeout).until(
        lambda d: d.execute_script(
            "var el = document.querySelector(arguments[0]);"
            "return !!el && parseFloat(getComputedStyle(el).opacity) > 0.99;",
            selector,
        )
    )



def test_loads_page_and_renders_main_sections(driver):
    landing_page = LandingPage(driver)

    landing_page.goto()

    assert landing_data.EXPECTED_TITLE.search(driver.title)
    landing_page.assert_visible(landing_page.main)

    for section_id in landing_data.MAIN_SECTIONS:
        landing_page.assert_visible(landing_page.section(section_id))


def test_opens_in_english_by_default(driver):
    landing_page = LandingPage(driver)

    landing_page.goto()

    lang_en = landing_data.LANGUAGE["english"]
    assert landing_page.html.get_attribute("lang") == lang_en["code"]
    assert landing_page.html.get_attribute("data-language") == lang_en["code"]
    assert landing_page.language_button("EN").get_attribute("aria-pressed") == "true"
    assert landing_page.language_button("TR").get_attribute("aria-pressed") == "false"
    assert lang_en["title"].search(driver.title)


def test_navigation_bar_anchors_point_to_existing_sections(driver):
    landing_page = LandingPage(driver)

    landing_page.goto()

    links = landing_page.nav_anchor_links
    assert len(links) > 0

    for link in links:
        href = link.get_dom_attribute("href")

        assert href
        assert len(driver.find_elements("css selector", href)) == 1


def test_switches_language_and_updates_visible_state(driver):
    landing_page = LandingPage(driver)

    landing_page.goto()
    landing_page.switch_language("TR")

    lang_tr = landing_data.LANGUAGE["turkish"]
    assert landing_page.html.get_attribute("lang") == lang_tr["code"]
    assert landing_page.html.get_attribute("data-language") == lang_tr["code"]
    assert landing_page.language_button("TR").get_attribute("aria-pressed") == "true"
    assert landing_page.language_button("EN").get_attribute("aria-pressed") == "false"
    assert lang_tr["title"].search(driver.title)
    assert lang_tr["description"].search(
        landing_page.meta_description.get_attribute("content")
    )
    landing_page.assert_visible(landing_page.heading(lang_tr["heading"]))

    landing_page.switch_language("EN")

    lang_en = landing_data.LANGUAGE["english"]
    assert landing_page.html.get_attribute("lang") == lang_en["code"]
    assert landing_page.language_button("EN").get_attribute("aria-pressed") == "true"
    assert lang_en["title"].search(driver.title)
    landing_page.assert_visible(landing_page.heading(lang_en["heading"]))


def test_key_contact_and_external_links_are_configured(driver):
    landing_page = LandingPage(driver)

    landing_page.goto()

    assert landing_data.LINKS["email"].search(
        landing_page.link("Email").get_attribute("href")
    )
    assert landing_data.LINKS["linkedin"].search(
        landing_page.links("LinkedIn")[-1].get_attribute("href")
    )
    assert landing_data.LINKS["github"].search(
        landing_page.link("GitHub").get_attribute("href")
    )

    for link_name in ["LinkedIn", "GitHub"]:
        link = landing_page.links(link_name)[-1]

        assert link.get_attribute("target") == "_blank"
        assert link.get_attribute("rel") == "noreferrer"


def test_cv_download_and_portrait_are_wired_up(driver):
    landing_page = LandingPage(driver)

    landing_page.goto()

    cv_link = landing_page.link("Download CV")
    assert landing_data.CV_FILE.search(cv_link.get_attribute("href"))
    assert cv_link.get_attribute("download") == landing_data.CV_DOWNLOAD_NAME

    _wait_for_intro(driver, ".portrait")

    portrait = driver.find_element(
        "css selector", "img[alt='Hamdi Can Ernalbantoğulları']"
    )
    assert portrait.is_displayed()

    assert landing_data.PORTRAIT_FILE.search(portrait.get_attribute("src"))


def test_mobile_viewport_keeps_primary_content_and_controls_visible(driver):
    landing_page = LandingPage(driver)

    landing_page.set_viewport(settings.MOBILE_VIEWPORT)
    landing_page.goto()

    landing_page.assert_visible(landing_page.link("Can"))
    landing_page.assert_visible(landing_page.language_button("TR"))
    landing_page.assert_visible(landing_page.language_button("EN"))
    landing_page.assert_visible(landing_page.navigation)
    landing_page.assert_visible(landing_page.contact_section)


def test_portrait_is_hidden_on_mobile_and_visible_on_desktop(driver):
    landing_page = LandingPage(driver)

    landing_page.set_viewport(settings.MOBILE_VIEWPORT)
    landing_page.goto()

    landing_page.assert_hidden(landing_page.portrait)

    landing_page.set_viewport(settings.DESKTOP_VIEWPORT)
    landing_page.goto()

    _wait_for_intro(driver, ".portrait")
    landing_page.assert_visible(landing_page.portrait)


def test_metadata_updates_for_both_languages(driver):
    landing_page = LandingPage(driver)

    landing_page.goto()

    lang_en = landing_data.LANGUAGE["english"]
    assert lang_en["description"].search(
        landing_page.meta_description.get_attribute("content")
    )
    assert lang_en["title"].search(landing_page.og_title.get_attribute("content"))
    assert lang_en["description"].search(
        landing_page.og_description.get_attribute("content")
    )
    assert landing_data.OG_IMAGE.search(landing_page.og_image.get_attribute("content"))

    landing_page.switch_language("TR")

    lang_tr = landing_data.LANGUAGE["turkish"]
    assert lang_tr["description"].search(
        landing_page.meta_description.get_attribute("content")
    )
    assert lang_tr["title"].search(landing_page.og_title.get_attribute("content"))
    assert lang_tr["description"].search(
        landing_page.og_description.get_attribute("content")
    )


def test_translated_elements_do_not_render_empty_after_language_switches(driver):
    landing_page = LandingPage(driver)

    landing_page.goto()

    for language in ["TR", "EN"]:
        landing_page.switch_language(language)
        elements = driver.find_elements("css selector", "[data-i18n]")

        assert elements
        assert all(
            element.get_attribute("textContent").strip() for element in elements
        )


def test_accessibility_landmarks_and_labels_follow_language(driver):
    landing_page = LandingPage(driver)

    landing_page.goto()

    skip = driver.find_element(
        "xpath", "//a[@aria-label='Skip to content' or normalize-space()='Skip to content']"
    )
    assert skip.get_attribute("href").endswith("#main")
    assert driver.find_element("css selector", "nav[aria-label='Primary navigation']")
    assert driver.find_element(
        "css selector", "[role='group'][aria-label='Language selection']"
    )

    landing_page.switch_language("TR")

    skip_tr = driver.find_element(
        "xpath", "//a[@aria-label='İçeriğe geç' or normalize-space()='İçeriğe geç']"
    )
    assert skip_tr.get_attribute("href").endswith("#main")
    assert driver.find_element(
        "css selector", "nav[aria-label='Birincil navigasyon']"
    )
    assert driver.find_element(
        "css selector", "[role='group'][aria-label='Dil seçimi']"
    )


def test_project_cards_keep_expected_public_project_titles(driver):
    landing_page = LandingPage(driver)

    landing_page.goto()

    for project_title in landing_data.PROJECT_TITLES:
        element = driver.find_element("xpath", f"//*[normalize-space()='{project_title}']")
        assert element.is_displayed()


def test_reference_note_is_visible_in_both_languages(driver):
    landing_page = LandingPage(driver)

    landing_page.goto()

    note = driver.find_element("css selector", "[data-i18n='refNote']")
    assert landing_data.REFERENCE_NOTES["english"].search(
        note.get_attribute("textContent")
    )

    landing_page.switch_language("TR")

    assert landing_data.REFERENCE_NOTES["turkish"].search(
        note.get_attribute("textContent")
    )


def test_tested_page_note_is_visible_in_both_languages(driver):
    landing_page = LandingPage(driver)

    landing_page.goto()

    command = driver.find_element("xpath", "//*[contains(text(), '$ pytest --all')]")
    assert command.is_displayed()

    note = driver.find_element("css selector", "[data-i18n='qa']")
    assert landing_data.QA_NOTES["english"].search(note.get_attribute("textContent"))

    landing_page.switch_language("TR")

    assert landing_data.QA_NOTES["turkish"].search(note.get_attribute("textContent"))


def test_static_assets_exist_on_disk():
    for asset_path in landing_data.PAGE_ASSETS:
        asset_file = settings.ROOT_DIR / asset_path

        assert asset_file.is_file()
        assert asset_file.stat().st_size > 0


def test_external_links_use_expected_blank_target_policy(driver):
    landing_page = LandingPage(driver)

    landing_page.goto()

    external_links = driver.find_elements("css selector", "a[target='_blank']")
    assert len(external_links) >= landing_data.MIN_EXTERNAL_LINKS

    for link in external_links:
        assert link.get_attribute("rel") == "noreferrer"


def test_tablet_viewport_keeps_primary_content_visible(driver):
    landing_page = LandingPage(driver)

    landing_page.set_viewport(settings.TABLET_VIEWPORT)
    landing_page.goto()

    landing_page.assert_visible(landing_page.navigation)
    landing_page.assert_visible(landing_page.main)
    landing_page.assert_visible(landing_page.contact_section)


def test_turkish_page_opens_in_turkish_with_seo_tags(driver):
    from selenium.webdriver.common.by import By

    driver.get(settings.TR_URL)

    assert driver.find_element(By.TAG_NAME, "html").get_attribute("lang") == "tr"
    assert landing_data.LANGUAGE["turkish"]["title"].search(driver.title)
    canonical = driver.find_element(By.CSS_SELECTOR, "link[rel=canonical]")
    assert canonical.get_attribute("href") == "https://can.is-a.dev/tr"
    hreflang_en = driver.find_element(By.CSS_SELECTOR, "link[hreflang=en]")
    assert hreflang_en.get_attribute("href") == "https://can.is-a.dev/"


def test_tc_labels_show_test_case_popup_on_hover_in_both_languages(driver):
    landing_page = LandingPage(driver)

    for url, lang_key in ((settings.BASE_URL, "english"), (settings.TR_URL, "turkish")):
        driver.get(url)
        for tc_id, expected_title in landing_data.TC_TOOLTIPS[lang_key].items():
            trigger = landing_page.tc_trigger(tc_id)
            tooltip = landing_page.tc_tooltip(tc_id)
            driver.execute_script(
                "arguments[0].scrollIntoView({block: 'center'});", trigger
            )
            landing_page.assert_hidden(tooltip)
            ActionChains(driver).move_to_element(trigger).perform()
            WebDriverWait(driver, 5).until(lambda d, el=tooltip: el.is_displayed())
            assert expected_title in tooltip.text
