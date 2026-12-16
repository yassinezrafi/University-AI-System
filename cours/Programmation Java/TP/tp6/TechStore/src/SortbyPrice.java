import java.util.Comparator;

public class SortbyPrice implements Comparator<Element> {
    public int compare(Element a, Element b) {
        if (a.getPrixArticle() > b.getPrixArticle()) {
            return 1;
        } else if (a.getPrixArticle() < b.getPrixArticle()) {
            return -1;
        } else {
            return 0;
        }
    }
}
