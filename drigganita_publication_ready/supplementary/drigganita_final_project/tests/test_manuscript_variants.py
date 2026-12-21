from research.manuscript_variants import table_with_reading, variant_differences


def test_jupiter_42_degree_variant_is_preserved_separately():
    ed = table_with_reading("Jupiter", "edition")
    var = table_with_reading("Jupiter", "manuscripts_CDE")
    assert ed["slow"][6] == 215
    assert var["slow"][6] == 227


def test_saturn_fast_capricorn_variants_are_preserved():
    ed = table_with_reading("Saturn", "edition")
    var = table_with_reading("Saturn", "manuscripts_CDE")
    assert ed["fast_capricorn"][12:14] == [325, 332]
    assert var["fast_capricorn"][12:14] == [315, 312]


def test_variant_register_has_three_numerically_distinct_readings():
    rows = variant_differences("Jupiter") + variant_differences("Saturn")
    assert len(rows) == 3
    assert [r["delta_arcmin"] for r in rows] == [12, -10, -20]
