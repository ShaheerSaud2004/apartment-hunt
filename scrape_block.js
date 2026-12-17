{
const FS={isForRent:{value:true},isForSaleByAgent:{value:false},isForSaleByOwner:{value:false},isNewConstruction:{value:false},isComingSoon:{value:false},isAuction:{value:false},isForSaleForeclosure:{value:false},beds:{min:1,max:1},monthlyPayment:{min:1800,max:2300},onlyRentalInUnitLaundry:{value:true},onlyRentalCatsAllowed:{value:true},onlyRentalSmallDogsAllowed:{value:true}};
const out={};
for (let page=1; page<=8; page++){
  const body={searchQueryState:{pagination:{currentPage:page},isMapVisible:false,mapBounds:{west:-74.75,east:-74.15,south:40.25,north:40.65},filterState:FS,isListVisible:true},wants:{cat1:["listResults"]},requestId:page,isDebugRequest:false};
  const r=await fetch('/async-create-search-page-state',{method:'PUT',headers:{'content-type':'application/json'},body:JSON.stringify(body),credentials:'include'});
  const j=await r.json(); const L=j.cat1?.searchResults?.listResults||[];
  for (const x of L){
    const units=(x.units||[]).filter(u=>String(u.beds)==='1');
    let price=x.unformattedPrice||null;
    if(units.length){const ps=units.map(u=>+String(u.price).replace(/[^0-9]/g,'')).filter(Boolean); if(ps.length) price=Math.min(...ps);}
    if(!price||price<1800||price>2300) continue;
    const hi=x.hdpData?.homeInfo||{};
    const path=(x.detailUrl||'').replace('https://www.zillow.com','').split('?')[0];
    out[path]=[path, x.buildingName||'', x.address||'', hi.city||'', hi.zipcode||'', x.latLong?.latitude||0, x.latLong?.longitude||0, price, hi.bathrooms||null, hi.livingArea||x.area||null, (x.imgSrc||'').split('?')[0].replace('https://photos.zillowstatic.com/',''), x.isBuilding?1:0];
  }
  if(L.length<40) break;
}
window.__apts=JSON.stringify(Object.values(out));
}
window.__apts.length
