public class ParcoursGuide extends Parcours {
    private String nomGuide;

    public ParcoursGuide(String intitule, String villeDepart, int duree, String nomGuide) {
        super(intitule, villeDepart, duree);
        this.nomGuide = nomGuide;
    }

    public String getNomGuide() {
        return nomGuide;
    }

    @Override
    public String toString() {
        return super.toString() + " - Guide : " + nomGuide;
    }
}
