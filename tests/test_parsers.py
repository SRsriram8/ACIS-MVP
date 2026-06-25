def test_placeholder_parser_contract():
    cowrie_event = {"eventid":"cowrie.command.input", "src_ip":"1.2.3.4", "input":"whoami"}
    assert cowrie_event["eventid"].startswith("cowrie")
