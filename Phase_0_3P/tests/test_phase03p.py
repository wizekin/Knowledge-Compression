import sys, unittest, hashlib, json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from phase03p_render_pbm import render, objhash, checkhash, Bitmap, validate

def fixture():
    model={"phase":"0.3N","model_sha256":"placeholder","source_text":"Original Unicode: café"}
    model["model_sha256"]=objhash({k:v for k,v in model.items() if k!="model_sha256"})
    spec={
      "phase":"0.3O","schema_version":"0.3O-1",
      "coordinate_space":"ABSTRACT_CANVAS_PIXELS_NOT_GEOGRAPHIC_COORDINATES",
      "specification_sha256":"",
      "input_spatial_model_sha256":model["model_sha256"],
      "source_model_snapshot":model,
      "layout":{"graph_panel":{"width":300,"height":260}},
      "location_primitives":[
        {"primitive_id":"visual:location:a","source_location_id":"a","display_label":"Café Alpha","source_label_verbatim":"Café Alpha","x":80,"y":100},
        {"primitive_id":"visual:location:b","source_location_id":"b","display_label":"Beta","source_label_verbatim":"Beta","x":220,"y":100}
      ],
      "edge_primitives":[
        {"primitive_id":"visual:edge:ab","from_xy":{"x":80,"y":100},"to_xy":{"x":220,"y":100},"relation_label_verbatim":"PIPELINE"}
      ],
      "measurement_primitives":[
        {"primitive_id":"visual:measurement:m1","x":400,"y":110,"glyph":"APPROXIMATE_VALUE","display_value":"~120 KM","measurement_id":"m1"}
      ],
      "qualifier_primitives":[
        {"primitive_id":"visual:qualifier:q1","x":400,"y":250,"glyph":"~","source_phrase_verbatim":"around 120 kilometres","shape":"SOLID_MARK","qualifier_id":"q1","binding_status":"BOUND_EXACT_PATH"}
      ],
      "incomplete_relationship_primitives":[
        {"primitive_id":"visual:incomplete:s1","sentence_id":"S1","missing_endpoint":"origin","no_edge_created":True}
      ],
      "context_reference_primitives":[
        {"primitive_id":"visual:context:c1","context_reference_id":"c1","reference_text_verbatim":"This","status":"UNRESOLVED"}
      ]
    }
    spec["specification_sha256"]=objhash({k:v for k,v in spec.items() if k!="specification_sha256"})
    return spec

def unpack_p4(data):
    parts=data.split(b"\n",2)
    assert parts[0]==b"P4"
    width,height=map(int,parts[1].split())
    return width,height,parts[2]

class Phase03PTests(unittest.TestCase):
    def test_fixture_is_valid(self):
        self.assertEqual(validate(fixture()),[])

    def test_all_font_glyphs_have_seven_rows(self):
        from phase03p_render_pbm import FONT
        self.assertTrue(FONT)
        self.assertTrue(all(len(rows)==14 for rows in FONT.values()))

    def test_wrong_phase_rejected(self):
        spec=fixture(); spec["phase"]="0.3N"
        spec["specification_sha256"]=objhash({k:v for k,v in spec.items() if k!="specification_sha256"})
        self.assertTrue(any("wrong Phase" in e for e in validate(spec)))

    def test_specification_digest_tampering_rejected(self):
        spec=fixture(); spec["location_primitives"][0]["display_label"]="Tampered"
        self.assertTrue(any("digest mismatch" in e for e in validate(spec)))

    def test_snapshot_digest_mismatch_rejected(self):
        spec=fixture(); spec["source_model_snapshot"]["source_text"]="changed"
        spec["specification_sha256"]=objhash({k:v for k,v in spec.items() if k!="specification_sha256"})
        self.assertTrue(any("source snapshot digest mismatch" in e for e in validate(spec)))

    def test_source_model_hash_reference_mismatch_rejected(self):
        spec=fixture(); spec["input_spatial_model_sha256"]="different"
        spec["specification_sha256"]=objhash({k:v for k,v in spec.items() if k!="specification_sha256"})
        self.assertTrue(any("source snapshot reference mismatch" in e for e in validate(spec)))

    def test_output_is_pbm_p4(self):
        pbm,side=render(fixture())
        self.assertTrue(pbm.startswith(b"P4\n"))

    def test_dimensions_and_row_stride_match_binary_payload(self):
        pbm,side=render(fixture()); w,h,payload=unpack_p4(pbm)
        self.assertEqual((w,h),(side["pbm_dimensions"]["width"],side["pbm_dimensions"]["height"]))
        self.assertEqual(len(payload),((w+7)//8)*h)
        self.assertEqual(side["pbm_row_stride_bytes"],(w+7)//8)

    def test_render_is_byte_deterministic(self):
        self.assertEqual(render(fixture())[0],render(fixture())[0])
        self.assertEqual(render(fixture())[1]["sidecar_sha256"],render(fixture())[1]["sidecar_sha256"])

    def test_pbm_hash_matches_exact_bytes(self):
        pbm,side=render(fixture())
        self.assertEqual(hashlib.sha256(pbm).hexdigest(),side["pbm_sha256"])

    def test_sidecar_hash_recomputes(self):
        _,side=render(fixture())
        self.assertTrue(checkhash(side,"sidecar_sha256"))

    def test_complete_input_spec_is_embedded_unchanged(self):
        spec=fixture(); _,side=render(spec)
        self.assertEqual(side["source_visual_spec_snapshot"],spec)

    def test_primitive_registry_includes_all_visual_primitives(self):
        _,side=render(fixture())
        self.assertEqual(side["primitive_count"],7)
        self.assertEqual(set(side["primitive_ids_rendered"]),{
            "visual:location:a","visual:location:b","visual:edge:ab",
            "visual:measurement:m1","visual:qualifier:q1",
            "visual:incomplete:s1","visual:context:c1"
        })

    def test_unsupported_unicode_is_reported_not_silently_lost(self):
        _,side=render(fixture())
        self.assertGreater(side["unsupported_font_characters_replaced_with_question_mark"].get("É",0),0)

    def test_unicode_original_remains_in_snapshot(self):
        spec=fixture(); _,side=render(spec)
        self.assertIn("Café Alpha",side["source_visual_spec_snapshot"]["location_primitives"][0]["display_label"])

    def test_pixel_polarity_is_explicit(self):
        _,side=render(fixture())
        self.assertEqual(side["pixel_polarity"],{"0":"white","1":"black"})

    def test_empty_bitmap_has_valid_p4_payload(self):
        b=Bitmap(1,1); data=b.p4(); w,h,payload=unpack_p4(data)
        self.assertEqual((w,h,len(payload)),(1,1,1))
        self.assertEqual(payload,b"\x00")

    def test_non_byte_aligned_width_uses_padding_bits(self):
        b=Bitmap(9,2); b.dot(8,0); data=b.p4(); w,h,payload=unpack_p4(data)
        self.assertEqual((w,h,len(payload)),(9,2,4))
        self.assertEqual(payload[0],0)
        self.assertEqual(payload[1],0x80)
        self.assertEqual(payload[2:],b"\x00\x00")

    def test_bitmap_draw_clips_at_edges(self):
        b=Bitmap(3,3); b.line(-10,-10,10,10); b.circle(0,0,2)
        self.assertEqual(len(b.p),9)

    def test_incomplete_relation_is_rendered_as_a_callout(self):
        _,side=render(fixture())
        self.assertIn("visual:incomplete:s1",side["primitive_ids_rendered"])
        self.assertTrue(any("not a lossless" in x.lower() for x in side["limits"]))

    def test_raster_is_explicitly_not_lossless_source_encoding(self):
        _,side=render(fixture())
        self.assertTrue(any("not a lossless encoding" in x.lower() for x in side["limits"]))
        self.assertIn("source_visual_spec_snapshot",side)

if __name__=="__main__": unittest.main()
