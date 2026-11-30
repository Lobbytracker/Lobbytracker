import config

# Database functions bind their default URL when the test modules import them.
config.DATABASE_URL = config.TEST_DATABASE_URL
