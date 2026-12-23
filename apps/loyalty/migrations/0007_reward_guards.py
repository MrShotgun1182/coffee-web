from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [("loyalty", "0006_rewardcampaign_grantwindow_rewardentry_rewardhold_and_more")]
    operations = [
        migrations.RunSQL(
            """
            CREATE FUNCTION loyalty_guard_rewards() RETURNS trigger LANGUAGE plpgsql AS $$
            BEGIN
                IF TG_TABLE_NAME = 'loyalty_rewardentry' THEN
                    RAISE EXCEPTION 'Reward entries are append-only' USING ERRCODE = '23514';
                END IF;
                IF (to_jsonb(OLD) - 'enabled') <> (to_jsonb(NEW) - 'enabled')
                    AND EXISTS (SELECT 1 FROM loyalty_grantwindow WHERE campaign_id = OLD.id) THEN
                    RAISE EXCEPTION 'Funded terms are frozen' USING ERRCODE = '23514';
                END IF;
                RETURN NEW;
            END;
            $$;
            CREATE TRIGGER loyalty_reward_ledger BEFORE UPDATE OR DELETE ON loyalty_rewardentry
            FOR EACH ROW EXECUTE FUNCTION loyalty_guard_rewards();
            CREATE TRIGGER loyalty_reward_terms BEFORE UPDATE ON loyalty_rewardcampaign
            FOR EACH ROW EXECUTE FUNCTION loyalty_guard_rewards();
            """,
            """
            DROP TRIGGER loyalty_reward_ledger ON loyalty_rewardentry;
            DROP TRIGGER loyalty_reward_terms ON loyalty_rewardcampaign;
            DROP FUNCTION loyalty_guard_rewards();
            """,
        )
    ]
