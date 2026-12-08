from interview_app import main


def test_main_prints_greeting(capsys):
    # capsys is a built-in pytest fixture that captures printed output
    main()

    captured = capsys.readouterr()
    assert captured.out == "Hello from interview-app!\n"
