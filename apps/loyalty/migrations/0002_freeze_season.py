from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [("loyalty", "0001_initial")]
    operations = [
        migrations.RunSQL(
            """
            CREATE FUNCTION loyalty_guard_season() RETURNS trigger LANGUAGE plpgsql AS $$
            BEGIN
                IF OLD.published_at IS NOT NULL THEN
                    RAISE EXCEPTION 'Published seasons are frozen' USING ERRCODE = '23514';
                END IF;
                RETURN NEW;
            END;
            $$;
            CREATE TRIGGER loyalty_freeze_season BEFORE UPDATE ON loyalty_season
            FOR EACH ROW EXECUTE FUNCTION loyalty_guard_season();
            """,
            """
            DROP TRIGGER loyalty_freeze_season ON loyalty_season;
            DROP FUNCTION loyalty_guard_season();
            """,
        ),
    ]
