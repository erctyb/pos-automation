import time
from pywinauto.application import Application

APP_PATH = r"C:\Program Files (x86)\Alberta Payments LLC\AlbertaPOS\alberta.exe"
WINDOW_TITLE_REGEX = ".*Alberta.*|.*Albie.*|.*POS.*"

# Leave empty if the POS login screen remembers previous credentials
POS_USERNAME = ""
POS_PASSWORD = ""

VOID_ITERATIONS = 15


def connect_or_launch_pos():
    try:
        app = Application(backend="uia").connect(title_re=WINDOW_TITLE_REGEX, timeout=3)
        print("[INFO] Connected to already running Albie POS.")
    except Exception:
        print("[INFO] Launching Albie POS...")
        app = Application(backend="uia").start(APP_PATH)
        time.sleep(5)
        app.connect(title_re=WINDOW_TITLE_REGEX, timeout=30)

    main_win = app.window(title_re=WINDOW_TITLE_REGEX)
    main_win.wait("visible", timeout=30)
    main_win.set_focus()
    return app, main_win


def login_with_previous_credentials(main_win):
    print("[INFO] Attempting login with previous credentials...")
    time.sleep(2)

    if POS_USERNAME:
        try:
            user_field = main_win.child_window(control_type="Edit", found_index=0)
            if user_field.exists(timeout=3) and not user_field.get_value():
                user_field.set_edit_text(POS_USERNAME)
        except Exception as e:
            print(f"[WARN] Username field skipped: {e}")

    if POS_PASSWORD:
        try:
            pass_field = main_win.child_window(control_type="Edit", found_index=1)
            if pass_field.exists(timeout=3):
                pass_field.set_edit_text(POS_PASSWORD)
        except Exception as e:
            print(f"[WARN] Password field skipped: {e}")

    for btn_name in ["Login", "Sign In", "Log In", "Submit", "Enter"]:
        try:
            login_btn = main_win.child_window(title_re=f".*{btn_name}.*", control_type="Button")
            if login_btn.exists(timeout=2):
                login_btn.click_input()
                print(f"[PASS] Clicked '{btn_name}' button.")
                time.sleep(3)
                return True
        except Exception:
            continue

    print("[INFO] No explicit login button found (POS may already be logged in).")
    return True


def add_sample_item(main_win):
    try:
        item_btn = main_win.child_window(title_re=".*Item.*|.*Test.*|.*Misc.*", control_type="Button", found_index=0)
        if item_btn.exists(timeout=3):
            item_btn.click_input()
            time.sleep(1)
            return True
    except Exception:
        pass

    main_win.type_keys("101{ENTER}", with_spaces=True)
    time.sleep(1)
    return True


def perform_void(main_win, iteration):
    print(f"\n--- Iteration {iteration}/{VOID_ITERATIONS}: Testing Void ---")
    add_sample_item(main_win)

    void_clicked = False
    for void_label in ["Void", "Void Item", "Void Line", "Void Order", "Void Transaction"]:
        try:
            void_btn = main_win.child_window(title_re=f".*{void_label}.*", control_type="Button")
            if void_btn.exists(timeout=2):
                void_btn.click_input()
                void_clicked = True
                print(f"[STEP] Clicked '{void_label}'.")
                break
        except Exception:
            continue

    if not void_clicked:
        raise RuntimeError("Could not locate any Void button on the current POS screen.")

    time.sleep(1)

    for confirm_label in ["Yes", "Confirm", "OK", "Submit"]:
        try:
            confirm_btn = main_win.child_window(title_re=f"^{confirm_label}$", control_type="Button")
            if confirm_btn.exists(timeout=2):
                confirm_btn.click_input()
                print(f"[STEP] Confirmed void popup ('{confirm_label}').")
                break
        except Exception:
            continue

    time.sleep(1)
    print(f"[PASS] Void iteration {iteration} completed.")


def run_void_stress_test():
    app, main_win = connect_or_launch_pos()
    login_with_previous_credentials(main_win)

    passed = 0
    failed = 0

    for i in range(1, VOID_ITERATIONS + 1):
        try:
            perform_void(main_win, i)
            passed += 1
        except Exception as err:
            failed += 1
            print(f"[FAIL] Iteration {i} failed: {err}")
            try:
                main_win.capture_as_image().save(f"void_fail_iter_{i}.png")
            except Exception:
                pass

    print("\n================ TEST SUMMARY ================")
    print(f"Total Runs : {VOID_ITERATIONS}")
    print(f"Passed     : {passed}")
    print(f"Failed     : {failed}")
    print("==============================================")


if __name__ == "__main__":
    run_void_stress_test()
