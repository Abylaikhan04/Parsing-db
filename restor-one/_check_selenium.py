try:
    import selenium
    print("selenium OK, version:", selenium.__version__)
except ImportError:
    print("selenium NOT installed")
