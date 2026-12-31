// Una batteria finta: su un PC virtuale non ce n'e' una, e quello che si vede su un portatile non si potrebbe provare.
// Si compila dentro NeferOS, che ha gia' il compilatore e gli intestazioni del kernel. Si cambia mentre va:
//   echo 42 >/sys/module/batteria/parameters/carica     quanto resta, in percento
//   echo 1 >/sys/module/batteria/parameters/corrente    con il cavo attaccato
#include <linux/module.h>
#include <linux/power_supply.h>

static struct power_supply *batteria, *presa;
static int carica = 87, corrente;

static int cambia(const char *testo, const struct kernel_param *quale)
{
	int errore = param_set_int(testo, quale);

	if (!errore && batteria) {
		power_supply_changed(batteria);
		power_supply_changed(presa);
	}
	return errore;
}

static const struct kernel_param_ops cambiabile = { .set = cambia, .get = param_get_int };
module_param_cb(carica, &cambiabile, &carica, 0644);
module_param_cb(corrente, &cambiabile, &corrente, 0644);

static enum power_supply_property dice[] = {
	POWER_SUPPLY_PROP_STATUS, POWER_SUPPLY_PROP_PRESENT, POWER_SUPPLY_PROP_TECHNOLOGY, POWER_SUPPLY_PROP_CAPACITY,
	POWER_SUPPLY_PROP_ENERGY_FULL_DESIGN, POWER_SUPPLY_PROP_ENERGY_FULL, POWER_SUPPLY_PROP_ENERGY_NOW, POWER_SUPPLY_PROP_POWER_NOW,
	POWER_SUPPLY_PROP_VOLTAGE_NOW, POWER_SUPPLY_PROP_MODEL_NAME, POWER_SUPPLY_PROP_MANUFACTURER,
};
static enum power_supply_property dice_la_presa[] = { POWER_SUPPLY_PROP_ONLINE };

static int leggi(struct power_supply *quale, enum power_supply_property cosa, union power_supply_propval *valore)
{
	switch (cosa) {
	case POWER_SUPPLY_PROP_STATUS:
		valore->intval = !corrente ? POWER_SUPPLY_STATUS_DISCHARGING : carica >= 100 ? POWER_SUPPLY_STATUS_FULL : POWER_SUPPLY_STATUS_CHARGING;
		break;
	case POWER_SUPPLY_PROP_PRESENT: valore->intval = 1; break;
	case POWER_SUPPLY_PROP_TECHNOLOGY: valore->intval = POWER_SUPPLY_TECHNOLOGY_LION; break;
	case POWER_SUPPLY_PROP_CAPACITY: valore->intval = carica; break;
	case POWER_SUPPLY_PROP_ENERGY_FULL_DESIGN: valore->intval = 41000000; break;
	case POWER_SUPPLY_PROP_ENERGY_FULL: valore->intval = 40000000; break;
	case POWER_SUPPLY_PROP_ENERGY_NOW: valore->intval = 400000 * carica; break;
	case POWER_SUPPLY_PROP_POWER_NOW: valore->intval = 9000000; break;
	case POWER_SUPPLY_PROP_VOLTAGE_NOW: valore->intval = 11400000; break;
	case POWER_SUPPLY_PROP_MODEL_NAME: valore->strval = "Finta"; break;
	case POWER_SUPPLY_PROP_MANUFACTURER: valore->strval = "NeferOS"; break;
	default: return -EINVAL;
	}
	return 0;
}

static int leggi_la_presa(struct power_supply *quale, enum power_supply_property cosa, union power_supply_propval *valore)
{
	valore->intval = corrente;
	return cosa == POWER_SUPPLY_PROP_ONLINE ? 0 : -EINVAL;
}

static const struct power_supply_desc la_batteria = {
	.name = "BAT0", .type = POWER_SUPPLY_TYPE_BATTERY, .properties = dice, .num_properties = ARRAY_SIZE(dice), .get_property = leggi,
};
static const struct power_supply_desc la_presa = {
	.name = "AC", .type = POWER_SUPPLY_TYPE_MAINS, .properties = dice_la_presa, .num_properties = ARRAY_SIZE(dice_la_presa), .get_property = leggi_la_presa,
};

static int __init arriva(void)
{
	struct power_supply_config niente = {};

	presa = power_supply_register(NULL, &la_presa, &niente);
	if (IS_ERR(presa))
		return PTR_ERR(presa);
	batteria = power_supply_register(NULL, &la_batteria, &niente);
	if (IS_ERR(batteria)) {
		power_supply_unregister(presa);
		return PTR_ERR(batteria);
	}
	return 0;
}

static void __exit se_ne_va(void)
{
	power_supply_unregister(batteria);
	power_supply_unregister(presa);
}

module_init(arriva);
module_exit(se_ne_va);
MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("Una batteria finta, per le prove di NeferOS");
