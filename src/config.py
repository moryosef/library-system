from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Library API"
    database_url: str  # חובה! אם לא יהיה ערך, האפליקציה תקרוס בעלייה (Fail Fast)

    # הגדרה לקריאה מקובץ .env
    model_config = SettingsConfigDict(env_file=".env")


# יצירת מופע יחיד (Singleton) של ההגדרות
settings = Settings()
