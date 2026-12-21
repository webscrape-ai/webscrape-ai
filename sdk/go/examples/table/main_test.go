package main

import (
	"strings"
	"testing"
)

func TestCorrectShipment(t *testing.T) {
	if !correctShipment(saved) {
		t.Fatal("rejected the saved ledger")
	}
	for name, markdown := range map[string]string{
		"reversed headings": strings.Replace(saved, "In | Out", "Out | In", 1),
		"shifted value":     strings.Replace(saved, "| Riga |  | 406 |", "| Riga | 406 |  |", 1),
		"lost cell":         strings.Replace(saved, "| Riga |  | 406 |", "| Riga | 406 |", 1),
		"missing depot":     strings.Replace(saved, "Riga", "Tallinn", 1),
		"duplicate depot":   saved + "\n| Riga |  | 406 |",
	} {
		if correctShipment(markdown) {
			t.Errorf("accepted %s", name)
		}
	}
}
