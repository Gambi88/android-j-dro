from pathlib import Path

def replace_once(path, old, new):
    p = Path(path)
    txt = p.read_text()
    assert old in txt, f"Pattern not found in {path}:\n{old[:120]}"
    p.write_text(txt.replace(old, new, 1))

# 1. moro_sound.h
replace_once(
    "kernel/sound/soc/codecs/moro_sound.h",
    "extern void moro_sound_hook_madera_pcm_probe(struct regmap *pmap);",
    "extern void moro_sound_hook_madera_pcm_probe(struct regmap *pmap);\n"
    "extern unsigned int moro_sound_write_hook(unsigned int reg, unsigned int val);",
)

# 2. moro_sound.c cleanups for modern Clang + NULL safety
replace_once(
    "kernel/sound/soc/codecs/moro_sound.c",
    "static int moro_sound, out3_ena, eq, headphone_mono, mic, reset = 0;",
    "static int moro_sound, eq, headphone_mono, mic, reset = 0;",
)
replace_once(
    "kernel/sound/soc/codecs/moro_sound.c",
    "static int out2l_mix_source, out2r_mix_source, out3l_mix_source, out3r_mix_source,",
    "static int out2l_mix_source, out2r_mix_source,",
)
replace_once(
    "kernel/sound/soc/codecs/moro_sound.c",
    "static bool bool_check(int bool);",
    "static bool bool_check(int val);",
)
replace_once(
    "kernel/sound/soc/codecs/moro_sound.c",
    "static unsigned int get_value(int reg, int mask, int shift)\n{\n\tunsigned int val;\n    \n\tmoon_read(reg, &val);",
    "static unsigned int get_value(int reg, int mask, int shift)\n{\n\tunsigned int val = 0;\n\tif (!map)\n\t\treturn 0;\n\tmoon_read(reg, &val);",
)
replace_once(
    "kernel/sound/soc/codecs/moro_sound.c",
    "static void set_value(int reg, int mask, int shift, int value)\n{\n\tunsigned int val;\n\n\tmoon_read(reg, &val);",
    "static void set_value(int reg, int mask, int shift, int value)\n{\n\tunsigned int val = 0;\n\tif (!map)\n\t\treturn;\n\tmoon_read(reg, &val);",
)
replace_once(
    "kernel/sound/soc/codecs/moro_sound.c",
    "static void set_eq_gains(bool reset)\n{\n\tunsigned int val;\n\tunsigned int gain1, gain2, gain3, gain4, gain5;",
    "static void set_eq_gains(bool reset)\n{\n\tunsigned int val = 0;\n\tunsigned int gain1, gain2, gain3, gain4, gain5;\n\tif (!map)\n\t\treturn;",
)

old_switch = (
    "\t\tif (eq){\n"
    "\t\t\t// hpout2 l\n"
    "\t\t\tcase MADERA_OUT2LMIX_INPUT_1_SOURCE:\n"
    "\t\t\t{\n"
    "\t\t\t\tval &= ~MADERA_MIXER_SOURCE_MASK;\n"
    "\t\t\t\tval |= (out2l_mix_source << MADERA_MIXER_SOURCE_SHIFT);\n"
    "\t\t\t\tbreak;\n"
    "\t\t\t}\n"
    "\t\t\t// hpout2 r\n"
    "\t\t\tcase MADERA_OUT2RMIX_INPUT_1_SOURCE:\n"
    "\t\t\t{\n"
    "\t\t\t\tval &= ~MADERA_MIXER_SOURCE_MASK;\n"
    "\t\t\t\tval |= (out2r_mix_source << MADERA_MIXER_SOURCE_SHIFT);\n"
    "\t\t\t\tbreak;\n"
    "\t\t\t}\n"
    "\t\t}\n"
    "\t\tif (mic){\n"
    "\t\t\t// mic down\n"
    "\t\t\tcase MADERA_ADC_DIGITAL_VOLUME_3L:\n"
    "\t\t\t{\n"
    "\t\t\t\tval &= ~MADERA_IN3L_DIG_VOL_MASK;\n"
    "\t\t\t\tval |= (mic_down_gain << MADERA_IN3L_DIG_VOL_SHIFT);\n"
    "\t\t\t\tbreak;\n"
    "\t\t\t}\n"
    "\t\t\t// mic up\n"
    "\t\t\tcase MADERA_ADC_DIGITAL_VOLUME_4L:\n"
    "\t\t\t{\n"
    "\t\t\t\tval &= ~MADERA_IN4L_DIG_VOL_MASK;\n"
    "\t\t\t\tval |= (mic_up_gain << MADERA_IN4L_DIG_VOL_SHIFT);\n"
    "\t\t\t\tbreak;\n"
    "\t\t\t}\n"
    "\t\t\t// mic hp\n"
    "\t\t\tcase MADERA_ADC_DIGITAL_VOLUME_1L:\n"
    "\t\t\t{\n"
    "\t\t\t\tval &= ~MADERA_IN1L_DIG_VOL_MASK;\n"
    "\t\t\t\tval |= (mic_hp_gain << MADERA_IN1L_DIG_VOL_SHIFT);\n"
    "\t\t\t\tbreak;\n"
    "\t\t\t}\n"
    "\t\t}"
)
new_switch = (
    "\t\tcase MADERA_OUT2LMIX_INPUT_1_SOURCE:\n"
    "\t\t\tif (eq) {\n"
    "\t\t\t\tval &= ~MADERA_MIXER_SOURCE_MASK;\n"
    "\t\t\t\tval |= (out2l_mix_source << MADERA_MIXER_SOURCE_SHIFT);\n"
    "\t\t\t}\n"
    "\t\t\tbreak;\n"
    "\t\tcase MADERA_OUT2RMIX_INPUT_1_SOURCE:\n"
    "\t\t\tif (eq) {\n"
    "\t\t\t\tval &= ~MADERA_MIXER_SOURCE_MASK;\n"
    "\t\t\t\tval |= (out2r_mix_source << MADERA_MIXER_SOURCE_SHIFT);\n"
    "\t\t\t}\n"
    "\t\t\tbreak;\n"
    "\t\tcase MADERA_ADC_DIGITAL_VOLUME_3L:\n"
    "\t\t\tif (mic) {\n"
    "\t\t\t\tval &= ~MADERA_IN3L_DIG_VOL_MASK;\n"
    "\t\t\t\tval |= (mic_down_gain << MADERA_IN3L_DIG_VOL_SHIFT);\n"
    "\t\t\t}\n"
    "\t\t\tbreak;\n"
    "\t\tcase MADERA_ADC_DIGITAL_VOLUME_4L:\n"
    "\t\t\tif (mic) {\n"
    "\t\t\t\tval &= ~MADERA_IN4L_DIG_VOL_MASK;\n"
    "\t\t\t\tval |= (mic_up_gain << MADERA_IN4L_DIG_VOL_SHIFT);\n"
    "\t\t\t}\n"
    "\t\t\tbreak;\n"
    "\t\tcase MADERA_ADC_DIGITAL_VOLUME_1L:\n"
    "\t\t\tif (mic) {\n"
    "\t\t\t\tval &= ~MADERA_IN1L_DIG_VOL_MASK;\n"
    "\t\t\t\tval |= (mic_hp_gain << MADERA_IN1L_DIG_VOL_SHIFT);\n"
    "\t\t\t}\n"
    "\t\t\tbreak;"
)
replace_once("kernel/sound/soc/codecs/moro_sound.c", old_switch, new_switch)

replace_once(
    "kernel/sound/soc/codecs/moro_sound.c",
    "static bool bool_check(int bool)\n{\n\tif ((bool == 0) || (bool == 1))\n\t\treturn true;\n\telse\n\t\treturn false;\n}",
    "static bool bool_check(int val)\n{\n\treturn (val == 0) || (val == 1);\n}",
)
replace_once(
    "kernel/sound/soc/codecs/moro_sound.c",
    "unsigned int out3l_mix2, out3r_mix2, eq_b1, eq_b2, eq_b3, eq_b4, eq_b5, mic3r, mic3l, mic4l, mic1l;",
    "unsigned int out3l_mix2 = 0, out3r_mix2 = 0, eq_b1 = 0, eq_b2 = 0, eq_b3 = 0, eq_b4 = 0, eq_b5 = 0, mic3l = 0, mic4l = 0, mic1l = 0;\n\tif (!map)\n\t\treturn sprintf(buf, \"MoroSound: codec not probed yet\\n\");",
)

# 3. drivers/base/regmap/regmap.c
replace_once(
    "kernel/drivers/base/regmap/regmap.c",
    "#undef LOG_DEVICE\n",
    "#undef LOG_DEVICE\n\n#ifdef CONFIG_MORO_SOUND\nunsigned int moro_sound_write_hook(unsigned int reg, unsigned int val);\n#endif\n",
)
replace_once(
    "kernel/drivers/base/regmap/regmap.c",
    "\tif (!regmap_writeable(map, reg))\n\t\treturn -EIO;\n\n\tif (!map->cache_bypass && !map->defer_caching) {",
    "\tif (!regmap_writeable(map, reg))\n\t\treturn -EIO;\n\n#ifdef CONFIG_MORO_SOUND\n\tval = moro_sound_write_hook(reg, val);\n#endif\n\n\tif (!map->cache_bypass && !map->defer_caching) {",
)
nohook_fn = (
    "\ttrace_regmap_reg_write(map, reg, val);\n\n"
    "\treturn map->reg_write(context, reg, val);\n"
    "}\n\n"
    "#ifdef CONFIG_MORO_SOUND\n"
    "int _regmap_write_nohook(struct regmap *map, unsigned int reg,\n"
    "\t\t  unsigned int val)\n"
    "{\n"
    "\tint ret;\n"
    "\tvoid *context = _regmap_map_get_context(map);\n\n"
    "\tif (!regmap_writeable(map, reg))\n"
    "\t\treturn -EIO;\n\n"
    "\tif (!map->cache_bypass && !map->defer_caching) {\n"
    "\t\tret = regcache_write(map, reg, val);\n"
    "\t\tif (ret != 0)\n"
    "\t\t\treturn ret;\n"
    "\t\tif (map->cache_only) {\n"
    "\t\t\tmap->cache_dirty = true;\n"
    "\t\t\treturn 0;\n"
    "\t\t}\n"
    "\t}\n\n"
    "#ifdef LOG_DEVICE\n"
    "\tif (map->dev && strcmp(dev_name(map->dev), LOG_DEVICE) == 0)\n"
    "\t\tdev_info(map->dev, \"%x <= %x\\n\", reg, val);\n"
    "#endif\n\n"
    "\ttrace_regmap_reg_write(map, reg, val);\n\n"
    "\treturn map->reg_write(context, reg, val);\n"
    "}\n"
    "#endif\n"
)
replace_once(
    "kernel/drivers/base/regmap/regmap.c",
    "\ttrace_regmap_reg_write(map, reg, val);\n\n\treturn map->reg_write(context, reg, val);\n}\n",
    nohook_fn,
)

# 4. sound/soc/codecs/Kconfig & Makefile
replace_once(
    "kernel/sound/soc/codecs/Kconfig",
    "\nendmenu",
    "\nconfig MORO_SOUND\n\tbool \"Sound control for S10 madera driver\"\n\tdefault n\n\nendmenu",
)
replace_once(
    "kernel/sound/soc/codecs/Makefile",
    "obj-$(CONFIG_SND_SOC_ZX_AUD96P22) += snd-soc-zx-aud96p22.o\n",
    "obj-$(CONFIG_SND_SOC_ZX_AUD96P22) += snd-soc-zx-aud96p22.o\nobj-$(CONFIG_MORO_SOUND)\t+= moro_sound.o\n",
)

# 5. sound/soc/codecs/cs47l92.c & madera.c
replace_once(
    "kernel/sound/soc/codecs/cs47l92.c",
    "#include \"wm_adsp.h\"\n",
    "#include \"wm_adsp.h\"\n\n#ifdef CONFIG_MORO_SOUND\n#include \"moro_sound.h\"\n#endif\n",
)
replace_once(
    "kernel/sound/soc/codecs/cs47l92.c",
    "\tmadera->dapm = snd_soc_codec_get_dapm(codec);\n",
    "\tmadera->dapm = snd_soc_codec_get_dapm(codec);\n\n#ifdef CONFIG_MORO_SOUND\n\tmoro_sound_hook_madera_pcm_probe(madera->regmap);\n#endif\n",
)
replace_once(
    "kernel/sound/soc/codecs/madera.c",
    "#include <sound/tlv.h>\n",
    "#include <sound/tlv.h>\n#ifdef CONFIG_MORO_SOUND\n#include \"moro_sound.h\"\n#endif\n",
)
replace_once(
    "kernel/sound/soc/codecs/madera.c",
    "\t/* Update Sample Rate 1 to 48kHz for cases when no AIF1 hw_params */\n",
    "#ifdef CONFIG_MORO_SOUND\n\tmoro_sound_hook_madera_pcm_probe(madera->regmap);\n#endif\n\n\t/* Update Sample Rate 1 to 48kHz for cases when no AIF1 hw_params */\n",
)
print("All MoroSound patches applied successfully!")