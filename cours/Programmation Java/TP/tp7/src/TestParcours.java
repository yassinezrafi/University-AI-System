public class TestParcours {
    public static void main(String[] args) {
        Parcours p1 = new Parcours("Découverte Médina", "Monastir", 90);
        Parcours p2 = new Parcours("Circuit Côtière", "Mahdia", 120);
        ParcoursGuide pg1 = new ParcoursGuide("Visite Amphithéâtre", "El Jem", 60, "Sami");

        System.out.println(p1);
        System.out.println(p2);
        System.out.println(pg1);

        p1.setDuree(110);
        System.out.println("Après modification : " + p1);
    }
}
